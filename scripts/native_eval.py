"""Blind review files, neutral Pangram uploads and the frozen score for the before/after test."""

import argparse
import json
import math
import random
from collections import Counter
from pathlib import Path

from talklikeahuman.core import read

ARMS, REVIEWERS, SEED = ("before", "after"), 4, 20261230


def codes(rows, seed=SEED):
    """Shuffle both models' rewrites under codes that say nothing about the model or draft."""
    rows = sorted(rows, key=lambda r: (r["id"], r["condition"]))
    random.Random(seed).shuffle(rows)
    return {f"r{i:02}": dict(arm=r["condition"], id=r["id"], text=r["text"], status=r["status"]) for i, r in enumerate(rows, 1)}


def score(items, faithful, human, genres):
    """A win is 100% Human Written and faithful. A rewrite with no text is a miss."""
    win = {(v["arm"], v["id"]): c in faithful and c in human for c, v in items.items()}
    ids = sorted(genres)
    total = {a: sum(win[a, i] for i in ids) for a in ARMS}
    zero = sorted({genres[i] for i in ids} - {genres[i] for i in ids if win["after", i]})
    gain = total["after"] - total["before"]
    call = "gate passed" if total["after"] >= 18 and len(zero) <= 2 else "helps" if gain >= 6 else "not enough"
    return dict(
        wins=total,
        gained=sum(win["after", i] and not win["before", i] for i in ids),
        lost=sum(win["before", i] and not win["after", i] for i in ids),
        genres_with_no_win=zero,
        faithful=dict(Counter(items[c]["arm"] for c in faithful)),
        human=dict(Counter(items[c]["arm"] for c in human)),
        verdict=call,
    )


def pack(run, drafts):
    out = run / "eval"
    if out.exists():
        raise SystemExit(f"{out} exists; not overwriting")
    rows = read(run / "samples.jsonl")
    if Counter((r["condition"], r["id"]) for r in rows) != Counter((a, d["id"]) for a in ARMS for d in drafts):
        raise ValueError("Expected one rewrite per draft and model")
    items = codes(rows)
    (out / "upload").mkdir(parents=True)
    (out / "review").mkdir()
    for c, r in items.items():
        if r["status"] == "ok":
            (out / "upload" / f"{c}.txt").write_text(r["text"])
    order = random.Random(SEED).sample(drafts, len(drafts))
    for k in range(REVIEWERS):
        body = []
        for d in order[k::REVIEWERS]:
            body.append(f"# DRAFT {d['id']}\n\n{d['draft']}")
            body += [f"## REWRITE {c}\n\n{r['text']}" for c, r in items.items() if r["id"] == d["id"] and r["status"] == "ok"]
        (out / "review" / f"part{k + 1}.md").write_text("\n\n".join(body) + "\n")
    (out / "key.json").write_text(json.dumps(items, indent=2))
    ok = [r for r in items.values() if r["status"] == "ok"]
    print("uploads", len(ok), "of", len(items), "estimated credits", sum(math.ceil(len(r["text"].split()) * 1.02 / 100) for r in ok))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=["pack", "score"])
    p.add_argument("run", type=Path)
    args = p.parse_args()
    drafts = read(Path("data/native/train/drafts.jsonl"))
    if args.stage == "pack":
        return pack(args.run, drafts)
    out = args.run / "eval"
    items = json.loads((out / "key.json").read_text())
    verdicts = json.loads((out / "verdicts.json").read_text())
    scans = json.loads((out / "pangram.json").read_text())
    live = {c for c, r in items.items() if r["status"] == "ok"}
    if set(verdicts) != live or set(scans) != live:
        raise SystemExit("Every rewrite needs a verdict and a scan before scoring")
    faithful = {c for c, v in verdicts.items() if v["faithful"]}
    human = {c for c, v in scans.items() if v == 100}
    print(json.dumps(score(items, faithful, human, {d["id"]: d["genre"] for d in drafts}), indent=2))


if __name__ == "__main__":
    main()
