"""Can Astra tell which rewrites keep a draft's meaning? Scored against verdicts blind reviewers already gave."""

import argparse
import json
import random
from collections import defaultdict
from pathlib import Path

from native_pairs import HEAD, ask, chunks, pack, run
from native_tighten import guard
from talklikeahuman.core import read

# Prompt and rule are settled on "dev". "test" is scored once, afterwards.
SETS = dict(
    dev=(Path("runs/native-first/eval"), Path("data/native/train/drafts.jsonl")),
    test=(Path("runs/native-tight/eval"), Path("data/native/test2/drafts.jsonl")),
)
REPEATS = 3
JUDGE = HEAD + (
    "Each item has a draft and a rewrite of it. Decide whether the rewrite keeps the draft's meaning. Wording, sentence order, tone "
    "and layout may differ freely. Go through the draft claim by claim and find each one in the rewrite, then go through the rewrite "
    "claim by claim and find each one in the draft. Look for anything lost, added or changed: facts, who did what, speaker, amounts, "
    "dates, order, conditions, negation, certainty, stance, advice or instructions, quotations. Garbled text that no longer states a "
    "point counts as lost.\n"
    "Return {id: {\"differences\": [{\"draft\": what the draft says, \"rewrite\": what the rewrite says or \"nothing\", \"size\": "
    "\"clear\" or \"slight\"}], \"faithful\": true or false}}.\n"
    "size is clear if a careful reader comparing the two would notice that the claim is different, lost or new, and slight if only a "
    "nuance moved. faithful is false if there is any clear difference. Judge each item on its own.\n\n"
)


def shaped(v):
    return (
        isinstance(v, dict)
        and isinstance(v.get("faithful"), bool)
        and isinstance(v.get("differences"), list)
        and all(isinstance(d, dict) and d.get("size") in ("clear", "slight") for d in v["differences"])
    )


def load(name):
    folder, drafts = SETS[name]
    key = json.loads((folder / "key.json").read_text())
    source = {d["id"]: d["draft"] for d in read(drafts)}
    return folder, key, {c: dict(draft=source[r["id"]], rewrite=r["text"]) for c, r in key.items()}


def judge(name, workers):
    """Three separate readings of every rewrite. Batches are reshuffled each time, and no batch repeats a draft."""
    folder, key, items = load(name)
    guard()
    jobs = []
    for k in range(REPEATS):
        by_arm = defaultdict(list)
        for c in random.Random(k).sample(sorted(items), len(items)):
            by_arm[key[c]["arm"]].append(c)
        batches = [b for codes in by_arm.values() for b in chunks(codes, 4)]
        jobs += [lambda b=b, k=k: (k, ask("codex", f"judge{k}", pack(JUDGE, {c: items[c] for c in b}), b, shaped)) for b in batches]
    out = {c: [None] * REPEATS for c in items}
    for k, reply in run(jobs, workers):
        for c, v in (reply or {}).items():
            out[c][k] = v
    (folder / "judge.json").write_text(json.dumps(out, indent=1))
    print("missing readings", sum(v is None for r in out.values() for v in r))
    guard()


def points(readings):
    """Votes for faithful, then fewer clear differences, then fewer slight ones. Missing readings count against."""
    votes = sum(bool(r and r["faithful"]) for r in readings)
    n = {s: sum(sum(d["size"] == s for d in r["differences"]) if r else 9 for r in readings) for s in ("clear", "slight")}
    return votes, -n["clear"], -n["slight"]


def score(name, need):
    folder, key, _ = load(name)
    readings = json.loads((folder / "judge.json").read_text())
    truth = {c: v["faithful"] for c, v in json.loads((folder / "verdicts.json").read_text()).items()}
    got = {c: points(r) for c, r in readings.items()}
    out = {}
    for bar in range(1, REPEATS + 1):
        passed = [c for c in got if got[c][0] >= bar]
        right = sum(truth[c] for c in passed)
        out[f"votes>={bar}"] = dict(passed=len(passed), right=right, precision=round(right / max(1, len(passed)), 3), found=round(right / sum(truth.values()), 3))
    split, wins, by_votes = 0, 0.0, 0
    for a in truth:
        for b in truth:
            if key[a]["id"] == key[b]["id"] and truth[a] and not truth[b]:
                split += 1
                wins += 0.5 if got[a] == got[b] else got[a] > got[b]
                by_votes += got[a][0] > got[b][0]
    out["split pairs"] = dict(pairs=split, picked_right=wins, by_votes_alone=by_votes)
    out["same verdict all three times"] = sum(got[c][0] in (0, REPEATS) for c in got)
    chosen = out[f"votes>={need}"]
    out["passed"] = chosen["precision"] >= 0.70 and chosen["found"] >= 0.50 and wins >= 0.75 * split
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["judge", "score"])
    p.add_argument("set", choices=SETS)
    p.add_argument("--workers", type=int, default=10)
    p.add_argument("--need", type=int, default=2, help="votes needed to call a rewrite faithful")
    args = p.parse_args()
    judge(args.set, args.workers) if args.action == "judge" else score(args.set, args.need)
