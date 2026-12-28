"""Build the local paired corpus and aggregate the locked 100-pair audit offline."""

import csv
import json
import random
import statistics
from collections import Counter
from pathlib import Path
from compare_generators import edit_fraction, tokens
from run_scale import MODELS, ROOT, RUN, frozen, result, V
from talklikeahuman.core import read, save, digest, sources
from talklikeahuman.data import clean, audit_overlap
from talklikeahuman.eval import check, prose

REPORT = Path("reports/scale")


def assessments(full=False):
    votes = {}
    for j in MODELS:
        for i in range(50 if full else 10):
            choices, grades = result("judge", j, i)
            for k, items in choices.items():
                for idx, g in zip(items, grades[k], strict=True):
                    by_judge = votes.setdefault(idx, {})
                    if j in by_judge:
                        raise ValueError("duplicate review")
                    by_judge[j] = g
    return votes


def measure(source, raw, votes):
    if set(votes) != (set(MODELS) if source["audit"] else set()):
        raise ValueError("missing or unexpected votes")
    draft = clean(raw)
    ref = source["reference"]
    anchor = draft.count(source["old"]) == 1
    ratio = len(draft.split()) / len(ref.split())
    edit = edit_fraction(ref, draft)
    surface = anchor and 0.7 <= ratio <= 1.3 and edit >= 0.1
    both = all(g == "P" for g in votes.values()) if votes else None
    eligible = (surface and both) if votes else None
    return dict(
        text=draft,
        raw_hash=digest(raw),
        votes=votes,
        anchor=anchor,
        ratio=ratio,
        edit=edit,
        flags=sorted(check(ref, draft)["flags"]),
        surface=surface,
        both=both,
        eligible=eligible,
    )


def build(full=False):
    root = ROOT / "full" if full else ROOT
    votes = assessments(full)
    rows = frozen()
    reserve = frozen("holdout")
    meta = {x["id"]: x for x in read(ROOT / "provenance.jsonl")}
    accounts = [x["account"] for x in meta.values() if x["account"]]
    if len(set(accounts)) != len(accounts):
        raise ValueError("duplicate account")
    if set(meta) != {s["id"] for s in rows + reserve}:
        raise ValueError("missing provenance")
    groups = {x["id"]: [x["reference"]] for x in rows + reserve}
    groups["@dev"] = [r["draft"] for r in read("benchmarks/dev.jsonl")]
    groups["@previous"] = [r["reference"] for r in sources("pilot/sources.tsv")]
    groups["@prose"] = [
        t
        for x in prose(
            "data/prose-test.json",
            json.loads(Path("benchmarks/manifest.json").read_text()),
        )
        for t in [x["draft"], *x["reserved"]]
    ]
    pairs = []
    for i in range(50):
        batch = {m: result("gen", m, i) for m in MODELS}
        for r in rows[i * 10 : i * 10 + 10]:
            sid = r["id"]
            item = meta[sid]
            if item["answer"] != r["answer_url"]:
                raise ValueError("metadata mismatch")
            candidates = {}
            for m, (prompts, outputs) in batch.items():
                values = measure(
                    dict(r, audit=full or r["audit"]),
                    outputs[sid],
                    votes.pop((sid, m), {}),
                )
                candidates[m] = dict(
                    model=MODELS[m],
                    variant=V[m],
                    prompt_hash=digest(prompts[sid]),
                    **values,
                )
                groups[sid].append(values["text"])
            distinct = tokens(candidates["codex"]["text"]) != tokens(
                candidates["gemini"]["text"]
            )
            item_source_hash = digest(r)
            if full:
                r = dict(r, initial_audit=r["audit"], audit=True)
            pairs.append(
                dict(
                    **r,
                    source_hash=item_source_hash,
                    provenance=item,
                    candidates=candidates,
                    distinct=distinct,
                )
            )
    if votes:
        raise ValueError("unused grades")
    audit_overlap(groups)
    save(root / "pairs.jsonl", pairs)
    save(root / "audited.jsonl", [r for r in pairs if r["audit"]])
    save(
        root / "shortlist.jsonl",
        [
            r
            for r in pairs
            if r["distinct"] and all(c["eligible"] for c in r["candidates"].values())
        ],
    )
    return pairs


def summary(rows):
    audit = [r for r in rows if r["audit"]]

    def arm(m):
        all_drafts = [r["candidates"][m] for r in rows]
        reviewed = [r["candidates"][m] for r in audit]
        return dict(
            median_edit=round(statistics.median(c["edit"] for c in all_drafts), 4),
            median_ratio=round(statistics.median(c["ratio"] for c in all_drafts), 4),
            anchor=sum(c["anchor"] for c in all_drafts),
            length=sum(0.7 <= c["ratio"] <= 1.3 for c in all_drafts),
            changed=sum(c["edit"] >= 0.1 for c in all_drafts),
            surface=sum(c["surface"] for c in all_drafts),
            flagged=dict(Counter(tag for c in all_drafts for tag in c["flags"])),
            reviewed_surface=sum(c["surface"] for c in reviewed),
            passes={j: sum(c["votes"][j] == "P" for c in reviewed) for j in MODELS},
            disagree=sum(
                sum(g == "P" for g in c["votes"].values()) == 1 for c in reviewed
            ),
            both=sum(c["both"] for c in reviewed),
            eligible=sum(c["eligible"] for c in reviewed),
            floors={
                str(t): sum(
                    c["both"]
                    and c["anchor"]
                    and 0.7 <= c["ratio"] <= 1.3
                    and c["edit"] >= t
                    for c in reviewed
                )
                for t in (0.05, 0.1, 0.15, 0.2, 0.3)
            },
        )

    def paired(items, metric):
        return dict(
            Counter(
                "+".join(m for m, c in r["candidates"].items() if c[metric])
                or "neither"
                for r in items
            )
        )

    return dict(
        sources=len(rows),
        audited=len(audit),
        distinct=sum(r["distinct"] for r in rows),
        words=sum(r["words"] for r in rows),
        min_words=min(r["words"] for r in rows),
        max_words=max(r["words"] for r in rows),
        **{m: arm(m) for m in MODELS},
        surface=paired(rows, "surface"),
        fidelity=paired(audit, "both"),
        eligible=paired(audit, "eligible"),
    )


def interval(rows, metric):
    # Resample review packets. Each contains five complete generation batches.
    diffs = [
        int(r["candidates"]["gemini"][metric]) - int(r["candidates"]["codex"][metric])
        for r in rows
        if r["audit"]
    ]
    if len(diffs) != 100:
        raise ValueError("unexpected audit size")
    blocks = [sum(diffs[i : i + 10]) for i in range(0, 100, 10)]
    rng = random.Random(42)
    boot = sorted(sum(rng.choices(blocks, k=10)) for _ in range(10000))
    return [boot[249], sum(diffs), boot[9749]]


def control_report(rows):
    from scale_review import CHANGES

    baseline = {r["id"]: r["candidates"] for r in rows}
    checks = []
    for judge in MODELS:
        key, grades = result("control", judge, 0)
        for tag, choices in key.items():
            for (sid, m), grade in zip(choices, grades[tag], strict=True):
                if CHANGES[sid][0] == m:
                    checks.append(
                        dict(
                            source=sid,
                            model=m,
                            judge=judge,
                            original=baseline[sid][m]["votes"][judge],
                            modified=grade,
                        )
                    )
    save(ROOT / "control-grades.jsonl", checks)
    return {
        j: sum(c["judge"] == j and c["modified"].startswith("F ") for c in checks)
        for j in MODELS
    }


def publish(rows, full=False):
    root = ROOT / "full" if full else ROOT
    report = REPORT / "full" if full else REPORT
    report.mkdir(exist_ok=True, parents=True)
    template = Path("scripts/scale.html").read_text()
    payload = json.dumps(rows, ensure_ascii=False).replace("<", "\\u003c")
    (root / "review.html").write_text(template.replace("__PAIRS__", payload))
    metrics = summary(rows)
    if not full and any(RUN.glob("control-*.json")):
        metrics["control_rejections_out_of_10"] = control_report(rows)
    if full:
        metrics["by_wave"] = {
            str(i): summary([r for r in rows if r["initial_audit"] == i])
            for i in (True, False)
        }
    else:
        metrics["gemini_minus_codex_pp"] = {
            k: interval(rows, k) for k in ("both", "eligible")
        }
    metrics["by_domain"] = {
        d: summary([r for r in rows if r["domain"] == d])
        for d in sorted({r["domain"] for r in rows})
    }
    metrics["by_length"] = {
        str(n): summary([r for r in rows if n <= r["words"] < end])
        for n, end in [(200, 250), (250, 300), (300, 400), (400, 601)]
    }
    (report / "summary.json").write_text(
        json.dumps(metrics, indent=2, sort_keys=True) + "\n"
    )
    with (report / "screen.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "source",
                "domain",
                "words",
                "audited",
                "generator",
                "edit_fraction",
                "length_ratio",
                "anchor",
                "surface",
                "codex_grade",
                "gemini_grade",
                "eligible",
                "output_hash",
            ]
        )
        for r in rows:
            for m, c in r["candidates"].items():
                writer.writerow(
                    [
                        r["id"],
                        r["domain"],
                        r["words"],
                        r["audit"],
                        m,
                        round(c["edit"], 5),
                        round(c["ratio"], 5),
                        c["anchor"],
                        c["surface"],
                        *[c["votes"].get(j, " ")[:1].strip() for j in MODELS],
                        c["eligible"],
                        c["raw_hash"],
                    ]
                )
    print(
        json.dumps(
            {k: v for k, v in metrics.items() if not k.startswith("by_")}, indent=2
        )
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--full", action="store_true")
    full = parser.parse_args().full
    publish(build(full), full)
