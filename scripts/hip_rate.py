"""Build the stage 1 hit-rate check: neutral upload files, blind review files and a private key."""

import argparse
import json
import math
import random
from pathlib import Path

from talklikeahuman.core import digest, read

ARMS = {("early-hot", 1): "early", ("final-hot", 1): "final"}


def assign(rows, scanned, seed=20261229):
    """Shuffle one-pass samples into neutral codes. Texts already scanned keep their old result."""
    picked = [dict(r, arm=ARMS[r["condition"], r["step"]]) for r in rows if (r["condition"], r["step"]) in ARMS]
    if any(r["status"] != "ok" for r in picked):
        raise ValueError("incomplete sample")
    picked.sort(key=lambda r: digest([seed, r["arm"], r["id"], r["seed"]]))
    random.Random(seed).shuffle(picked)
    return {
        f"s{i:02}": dict(arm=r["arm"], id=r["id"], seed=r["seed"], text=r["text"], prior=scanned.get(r["text"]))
        for i, r in enumerate(picked, 1)
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("run", type=Path)
    args = p.parse_args()
    out = args.run / "rate"
    if out.exists():
        raise SystemExit(f"{out} exists; not overwriting")
    picks = json.loads((args.run / "picks.json").read_text())["pangram"]
    scanned = {(args.run / f"pick-{d}.txt").read_text(): picks[d] for d in ("a01", "a02", "a03", "a04")}
    items = assign(read(args.run / "samples.jsonl"), scanned)
    (out / "upload").mkdir(parents=True)
    (out / "review").mkdir()
    for code, r in items.items():
        if not r["prior"]:
            (out / "upload" / f"{code}.txt").write_text(r["text"])
    for d in ("a01", "a02", "a03", "a04"):
        draft = Path(f"runs/astra4/texts/{d}-draft.txt").read_text().strip()
        body = "\n\n".join(f"# CANDIDATE {c}\n\n{r['text']}" for c, r in items.items() if r["id"] == d)
        (out / "review" / f"{d}.md").write_text(f"# ORIGINAL\n\n{draft}\n\n{body}\n")
    (out / "key.json").write_text(json.dumps(items, indent=2))
    new = [r for r in items.values() if not r["prior"]]
    print("total", len(items), "to upload", len(new), "already scanned", {c: r["prior"] for c, r in items.items() if r["prior"]})
    print("estimated credits", sum(math.ceil(len(r["text"].split()) * 1.02 / 100) for r in new))


if __name__ == "__main__":
    main()
