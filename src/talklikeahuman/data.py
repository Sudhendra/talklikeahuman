"""Build matched, disjoint SFT and preference splits from reviewed local drafts."""

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from .core import REWRITE, digest, read, save, sources, draft_prompt
from .eval import norm, check, grams, prose


def table(path):
    if not path.exists():
        return {}
    with path.open(encoding="utf8") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    result = {r["id"]: r for r in rows}
    if len(result) != len(rows):
        raise ValueError("duplicate review")
    return result


def clean(text):
    return re.sub(
        r"^Here(?: is|'s) (?:the |a |an )?(?:revised|polished|edited)[^\n:]*:\s*\n+",
        "",
        text,
    ).strip()


def audit_overlap(groups):
    """Check exact, five-word shingle overlap and excerpt containment across families."""
    index = defaultdict(list)
    seen = {}
    for family, texts in groups.items():
        for s in texts:
            if not norm(s):
                raise ValueError("empty document")
            key = digest(norm(s))
            if key in seen and seen[key] != family:
                raise ValueError(f"exact overlap {family} {seen[key]}")
            if key in seen:
                continue
            seen[key] = family
            g = grams(s)
            matches = Counter(
                ref for token in g for ref in index[token] if ref[0] != family
            )
            for (other, _, length), count in matches.items():
                if (
                    count / (len(g) + length - count) >= 0.8
                    or count / min(len(g), length) >= 0.9
                ):
                    raise ValueError(f"near overlap {family} {other}")
            for token in g:
                index[token].append((family, key, len(g)))


def instruction(draft):
    return [{"role": "user", "content": REWRITE + "\n\n" + draft}]


def pair(r, i, draft, a, b):
    return dict(
        family=r["id"],
        pair_id=f"{r['id']}-{i}",
        axis=r["axis"] if r["role"] == "fact" else "style",
        prompt=instruction(draft),
        chosen=a,
        rejected=b,
    )


def validate(sft, control, reversal):
    if {r["family"] for r in sft} & {r["family"] for r in control}:
        raise ValueError("SFT leakage")
    if len({r["pair_id"] for r in control}) != len(control):
        raise ValueError("duplicate pair")
    twins = defaultdict(list)
    for a, b in zip(control, reversal, strict=True):
        if (a["pair_id"], a["family"], a["axis"]) != (
            b["pair_id"],
            b["family"],
            b["axis"],
        ):
            raise ValueError("arms differ")
        if norm(a["chosen"]) == norm(a["rejected"]):
            raise ValueError("same alternatives")
        if a["axis"] == "style":
            if a != b:
                raise ValueError("style mismatch")
        else:
            twins[a["family"]].append((a, b))
    for rows in twins.values():
        if len(rows) != 2:
            raise ValueError("incomplete twins")
        (a, b), (c, d) = rows

        def options(p):
            return p["chosen"], p["rejected"]

        if (
            a != b
            or options(a) != options(c)
            or options(b) != options(d)[::-1]
            or c["prompt"] == d["prompt"]
            or a["prompt"] == c["prompt"]
        ):
            raise ValueError("invalid label reversal")


def review_hash(rows):
    return digest(
        [
            {
                k: r[k]
                for k in (
                    "id",
                    "variant",
                    "source_hash",
                    "prompt_hash",
                    "text",
                    "status",
                    "model",
                    "seed",
                )
            }
            for r in rows
        ]
    )


def build(folder, out, external, bench=Path("benchmarks")):
    src = sources(folder / "sources.tsv")
    reviews = table(folder / "review.tsv")
    repairs = table(folder / "repairs.tsv")
    styles = table(folder / "style.tsv")
    rows = read(folder / "drafts.jsonl") + read(folder / "light.jsonl")
    meta = json.loads((folder / "provenance.json").read_text())
    if not all(meta[k].strip() for k in ("origin", "reviewer", "allowed_uses")):
        raise ValueError("missing source provenance or reviewer")
    if review_hash(rows) != meta["review_hash"]:
        raise ValueError("drafts differ from reviewed texts")
    ids = {s["id"] for s in src}
    if set(reviews) != ids or not (set(styles) | set(repairs)) <= ids:
        raise ValueError("review IDs differ")
    index = {(r["id"], r["variant"]): r for r in rows}
    if len(index) != len(rows) or set(index) != {(i, v) for i in ids for v in range(4)}:
        raise ValueError("incomplete candidates")
    reserved = prose(external, json.loads((bench / "manifest.json").read_text()))
    groups = {
        "@test": [t for x in reserved for t in [x["draft"], *x["reserved"]]],
        "@dev": [x["draft"] for x in read(bench / "dev.jsonl")],
    }
    audit = []
    sft = []
    control = []
    reversal = []
    decisions = []
    for r in src:
        fid, ref, old, new = r["id"], r["reference"], r["old"], r["new"]
        if fid.startswith("@"):
            raise ValueError("reserved family ID")
        groups[fid] = [ref]
        usable = []
        for v in (2, 3, 1, 0):
            raw = index[fid, v]
            if raw["source_hash"] != digest(r) or raw["prompt_hash"] != digest(
                draft_prompt(r, v)
            ):
                raise ValueError("source or prompt changed")
            text = clean(raw["text"])
            if text:
                groups[fid].append(text)
            reason = reviews[fid][f"v{v}"].strip()
            if not reason:
                raise ValueError("missing review")
            ok = raw["status"] == "ok" and reason == "ok"
            metrics = check(ref, text)
            audit.append(
                dict(
                    id=fid,
                    variant=v,
                    domain=r["domain"],
                    accepted=ok,
                    review=reason,
                    wrapper_removed=text != raw["text"],
                    **metrics,
                )
            )
            if ok and norm(text) != norm(ref) and all(t != text for _, t in usable):
                usable.append((str(v), text))
        raw_count = len(usable)
        if fid in repairs:
            patch = repairs[fid]
            groups[fid].append(patch["text"])
            if (
                r["role"] != "fact"
                or patch["variant"] not in {"0", "1", "2", "3"}
                or norm(patch["text"]) == norm(ref)
            ):
                raise ValueError("invalid repair")
            usable.append(("repair-" + patch["variant"], patch["text"]))
        selected = []
        if r["role"] == "sft" and usable:
            v, t = usable[0]
            selected = [v]
            sft.append(
                dict(
                    family=fid,
                    messages=instruction(t) + [dict(role="assistant", content=ref)],
                )
            )
        if r["role"] == "style" and fid in styles and usable:
            v, t = usable[0]
            foil = styles[fid]["foil"]
            if norm(foil) in {norm(t), norm(ref)}:
                raise ValueError("invalid style foil")
            groups[fid].append(foil)
            selected = [v]
            p = pair(r, 0, t, ref, foil)
            control.append(p)
            reversal.append(p)
        if r["role"] == "fact":
            safe = [(v, t) for v, t in usable if t.count(old) == 1 and new not in t]
            if len(safe) >= 2:
                (v, t), (u, z) = safe[:2]
                selected = [v, u]
                alt = ref.replace(old, new)
                twin = z.replace(old, new)
                if twin.replace(new, old) != z:
                    raise ValueError("ambiguous mutation")
                groups[fid].extend([alt, twin])
                first = pair(r, 0, t, ref, alt)
                control.extend([first, pair(r, 1, z, ref, alt)])
                reversal.extend([first, pair(r, 1, twin, alt, ref)])
        decisions.append(
            dict(family=fid, role=r["role"], accepted_raw=raw_count, selected=selected)
        )
    audit_overlap(groups)
    validate(sft, control, reversal)
    for name, records in (
        ("audit", audit),
        ("selection", decisions),
        ("sft", sft),
        ("control", control),
        ("reversal", reversal),
    ):
        save(out / (name + ".jsonl"), records)
    summary = dict(
        cost_usd=sum(r["cost_usd"] for r in rows)
        if all(r.get("cost_usd") is not None for r in rows)
        else None,
        sources=len(src),
        drafts=len(rows),
        accepted_by_prompt=[
            sum(x["accepted"] and x["variant"] == v for x in audit) for v in range(4)
        ],
        wrappers=sum(x["wrapper_removed"] for x in audit),
        families_with_pass=sum(bool(x["accepted_raw"]) for x in decisions),
        exported_families=sum(bool(x["selected"]) for x in decisions),
        sft=len(sft),
        pairs_per_arm=len(control),
        fact_pairs_per_arm=sum(x["axis"] != "style" for x in control),
        excluded=[x["family"] for x in decisions if not x["selected"]],
        missed_by_rules=sum(not x["accepted"] and not x["flags"] for x in audit),
        rule_clear=sum(not x["flags"] for x in audit),
        reserved_prose=len(reserved),
        input_hash=digest([src, reviews, styles, repairs, meta, groups["@dev"]]),
    )
    (out / "metrics.json").write_text(json.dumps(summary, indent=2) + "\n")
    return summary


def packet(folder, out):
    """Export a local request file for a separate generator, without sending it."""
    save(
        out,
        (
            dict(
                id=r["id"],
                variant=v,
                source_hash=digest(r),
                prompt=draft_prompt(r, v),
                prompt_hash=digest(draft_prompt(r, v)),
                text="",
            )
            for r in sources(folder / "sources.tsv")
            for v in range(4)
        ),
    )


def prepare_review(folder, out, answers=None, model=None):
    """Bind the review template to the exact request/response texts."""
    src = sources(folder / "sources.tsv")
    out.mkdir(exist_ok=True, parents=True)
    if (out / "review.tsv").exists() or (out / "provenance.json").exists():
        raise ValueError("refusing to overwrite an existing review")
    if answers:
        if not model:
            raise ValueError("identify the generator with --model")
        if any((out / f).exists() for f in ("drafts.jsonl", "light.jsonl")):
            raise ValueError("use a fresh folder for imports")
        responses = read(answers)
        by_key = {(x["id"], x["variant"]): x for x in responses}
        if len(by_key) != len(responses) or set(by_key) != {
            (r["id"], v) for r in src for v in range(4)
        }:
            raise ValueError("incomplete or duplicate responses")
        records = []
        for r in src:
            for v in range(4):
                x = by_key[r["id"], v]
                if (
                    x["source_hash"] != digest(r)
                    or x["prompt_hash"] != digest(draft_prompt(r, v))
                    or not x["text"].strip()
                ):
                    raise ValueError("invalid response")
                records.append(
                    dict(
                        id=r["id"],
                        variant=v,
                        text=x["text"],
                        model=model,
                        seed=None,
                        source_hash=digest(r),
                        prompt_hash=x["prompt_hash"],
                        status="ok",
                        cost_usd=None,
                    )
                )
        save(out / "drafts.jsonl", [x for x in records if x["variant"] < 2])
        save(out / "light.jsonl", [x for x in records if x["variant"] >= 2])
    rows = read(out / "drafts.jsonl") + read(out / "light.jsonl")
    if folder.resolve() != out.resolve():
        (out / "sources.tsv").write_bytes((folder / "sources.tsv").read_bytes())
    with (out / "review.tsv").open("x", encoding="utf8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["id", "v0", "v1", "v2", "v3"])
        for r in src:
            w.writerow([r["id"], "", "", "", ""])
    meta = dict(review_hash=review_hash(rows), origin="", reviewer="", allowed_uses="")
    (out / "provenance.json").write_text(json.dumps(meta, indent=2) + "\n")
