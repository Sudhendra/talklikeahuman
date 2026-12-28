"""Offline preview of source-disjoint SFT and factual preference examples."""

import json
from collections import Counter, defaultdict
from pathlib import Path
import random
from fact_edits import mutate
from run_scale import ROOT, MODELS, result, frozen
from score_scale import build
from talklikeahuman.core import digest, save, read, sources
from talklikeahuman.data import audit_overlap, instruction, pair, validate
from talklikeahuman.eval import prose

OUT = ROOT / "training"
REPORT = Path("reports/scale/full")
SEED = 732
# Extra exclusions after inspecting context. Never promote failed reviews.
EXCLUDE = {
    "p018": "Completing a degree may coincide with passing the thesis.",
    "p057": "Question language unavailable to validate the language change.",
    "p089": "Moving the icon left conflicts with the preference for the right side.",
    "p096": "Code execution trace requires a separate state check.",
    "p149": "The team printer could be at reception.",
    "p157": "Claim depends on the contents of an unseen question and answer.",
    "p158": "Changes behavior attributed to a specific interface component.",
    "p168": "A new screen name and separate work account can describe the same goal.",
    "p176": "The object being backed up depends on the source question.",
    "p215": "The example depends on missing shapes in an image.",
    "p218": "The room example also mentions a three-bed limit.",
    "p254": "Attribution depends on unseen comments.",
    "p318": "External reference cannot be checked within the passage.",
    "p324": "Several and exactly two are weakly distinguished in context.",
    "p353": "Changes a cited programming example.",
    "p429": "The displayed grade depends on other scores.",
    "p432": "The price is attributed to a specific retailer.",
    "p457": "Changing the dice count may affect starting totals.",
    "p482": "Both stem adjustments are valid ways to change reach.",
}


def proposals():
    records = {}
    for i in range(25):
        texts, edits = result("edit", "codex", i)
        verdicts = {m: result("verify", m, i)[1] for m in MODELS}
        for sid, edit in edits.items():
            if sid in records:
                raise ValueError("duplicate proposal")
            votes = {m: grades[sid] for m, grades in verdicts.items() if sid in grades}
            try:
                mutate(texts[sid], edit)
                stage = (
                    "accepted"
                    if all(v == "P" for v in votes.values())
                    else "verification failed"
                )
            except ValueError as exc:
                stage = str(exc)
            if set(votes) != (
                set(MODELS) if stage in ("accepted", "verification failed") else set()
            ):
                raise ValueError("incomplete edit review")
            records[sid] = dict(
                edit=edit, verdicts=votes, stage=stage, triplet_hash=digest(texts[sid])
            )
    return records


def triplet(row):
    return [row["reference"], *[row["candidates"][m]["text"] for m in MODELS]]


def route(row, proposal):
    # Keep an unverified or unmatched author out of both arms.
    p = row["provenance"]
    if not p["current_license"] or not p["account"] or not p["profile_matches"]:
        return "provenance"
    if (p["edited"] or p["created"] or "unknown") >= "2022-11-30":
        return "recent revision"
    if row["id"] in EXCLUDE:
        return "context exclusion"
    usable = [c for c in row["candidates"].values() if c["eligible"]]
    if not usable:
        return "no eligible draft"
    if proposal:
        if proposal["triplet_hash"] != digest(triplet(row)):
            raise ValueError("draft drift")
        # A verifier may have found an issue with the base text. Quarantine this family.
        if proposal["stage"] == "verification failed":
            return "verification failed"
        if len(usable) == 2 and row["distinct"] and proposal["stage"] == "accepted":
            return "fact"
    return "sft"


def orient(row, edit, reverse, swap):
    # The baseline world (original vs changed) and generator order are independent.
    original = triplet(row)
    alternate = mutate(original, edit)
    worlds = [original, alternate]
    a, b = worlds[reverse], worlds[not reverse]
    r = dict(id=row["id"], role="fact", axis=edit[0])
    first = pair(r, 0, a[1 + swap], a[0], b[0])
    control = [first, pair(r, 1, a[2 - swap], a[0], b[0])]
    reversal = [first, pair(r, 1, b[2 - swap], b[0], a[0])]
    return control, reversal


def stratified(rows, n, rng):
    buckets = defaultdict(list)
    for r in rows:
        buckets[(r["domain"], sum(r["words"] >= t for t in (250, 300, 400)))].append(r)
    ranked = []
    for group in buckets.values():
        rng.shuffle(group)
        ranked.extend(
            ((i + 0.5) / len(group), rng.random(), r) for i, r in enumerate(group)
        )
    chosen = [r for _, _, r in sorted(ranked)[:n]]
    rng.shuffle(chosen)
    return chosen


def initial_groups(rows):
    groups = {r["id"]: triplet(r) for r in rows}
    groups.update({r["id"]: [r["reference"]] for r in frozen("holdout")})
    groups["@dev"] = [r["draft"] for r in read("benchmarks/dev.jsonl")]
    groups["@previous"] = [r["reference"] for r in sources("pilot/sources.tsv")]
    groups["@prose"] = [
        t
        for r in prose(
            "data/prose-test.json",
            json.loads(Path("benchmarks/manifest.json").read_text()),
        )
        for t in [r["draft"], *r["reserved"]]
    ]
    return groups


def export():
    rows = build(full=True)
    edits = proposals()
    expected = {
        r["id"]
        for r in rows
        if all(c["votes"]["codex"] == "P" for c in r["candidates"].values())
    }
    if expected != set(edits):
        raise ValueError("edit coverage")
    groups = initial_groups(rows)
    by_id = {r["id"]: r for r in rows}
    roles = {r["id"]: route(r, edits.get(r["id"])) for r in rows}

    def pool(role):
        return [r for r in rows if roles[r["id"]] == role]

    facts = pool("fact")
    if not facts:
        raise ValueError("no twins")
    sft_pool = pool("sft")
    rng = random.Random(SEED)
    # Keep all acceptable swaps in the bank. Match the preview to the 60/40 plan.
    n = min(len(facts), round(len(sft_pool) * 2 / 3))
    if not n:
        raise ValueError("not enough disjoint source families")
    selected = stratified(facts, n, rng)
    supervised = stratified(sft_pool, min(len(sft_pool), round(n * 1.5)), rng)
    for r in facts + sft_pool:
        roles[r["id"]] = "reserve"
    bank = []
    for row in facts:
        sid = row["id"]
        edit = edits[sid]["edit"]
        changed = mutate(triplet(row), edit)
        groups[sid].extend(changed)
        bank.append(dict(family=sid, edit=edit, original=triplet(row), changed=changed))
    audit_overlap(groups)
    control, reversal, sft = [], [], []
    index = {}
    for r in supervised:
        sid = r["id"]
        m = next(m for m, c in r["candidates"].items() if c["eligible"])
        draft = r["candidates"][m]["text"]
        index[sid] = dict(generator=m, row=len(sft))
        roles[sid] = "sft"
        sft.append(
            dict(
                family=sid,
                messages=instruction(draft)
                + [dict(role="assistant", content=r["reference"])],
            )
        )
    # Four cells cross the starting world with the generator shown first.
    cells = [(False, False), (True, True), (True, False), (False, True)]
    for i, row in enumerate(selected):
        if i % 4 == 0:
            rng.shuffle(cells)
        reverse, swap = cells[i % 4]
        sid = row["id"]
        a, b = orient(row, edits[sid]["edit"], reverse, swap)
        index[sid] = dict(
            first_world="changed" if reverse else "original",
            first_generator=list(MODELS)[int(swap)],
            row=len(control),
        )
        roles[sid] = "fact"
        control.extend(a)
        reversal.extend(b)
    validate(sft, control, reversal)
    decisions = []
    for sid, r in by_id.items():
        decisions.append(
            dict(
                family=sid,
                domain=r["domain"],
                role=roles[sid],
                reason=EXCLUDE.get(sid),
                proposal=edits.get(sid),
                selection=index.get(sid),
                source_hash=r["source_hash"],
                source_url=r["answer_url"],
                author=r["author"],
                profile=r["author_profile"],
                metadata=r["provenance"],
                review_digest=digest(r["candidates"]),
            )
        )
    outputs = {
        "sft.jsonl": sft,
        "control.dpo.jsonl": control,
        "reversal.dpo.jsonl": reversal,
        "counterfactuals.jsonl": bank,
        "decisions.jsonl": decisions,
    }
    for file, items in outputs.items():
        save(OUT / file, items)
    metrics = dict(
        seed=SEED,
        source_count=len(rows),
        proposed=sum(bool(d["edit"]) for d in edits.values()),
        proposal_outcome=Counter(d["stage"] for d in edits.values()),
        roles=Counter(roles.values()),
        bank_axes=Counter(x["edit"][0] for x in bank),
        selected_axes=Counter(r["axis"] for r in control[::2]),
        starting_world=Counter(index[r["id"]]["first_world"] for r in selected),
        first_generator=Counter(index[r["id"]]["first_generator"] for r in selected),
        by_domain={
            role: Counter(r["domain"] for r in pool(role)) for role in ("fact", "sft")
        },
        files={
            name: dict(records=len(items), digest=digest(items))
            for name, items in outputs.items()
        },
    )
    REPORT.mkdir(exist_ok=True, parents=True)
    (REPORT / "training.json").write_text(
        json.dumps(metrics, indent=2, sort_keys=True) + "\n"
    )
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    export()
