"""Pack a blind audit: 40 kept pairs plus 10 planted drafts with known differences, then score the verdicts."""

import argparse
import json
import os
import random
from collections import Counter
from pathlib import Path

from talklikeahuman.core import read

DATA = Path(os.getenv("NATIVE_DATA", "data/native"))
OUT = Path("runs/native") / ("audit" if DATA.name == "native" else f"audit-{DATA.name}")


def pick(tasks, kept=40, planted=10, seed=40):
    """One draft per piece, kept drafts spread across models, plus drafts that failed their first check."""
    rng, used, out = random.Random(seed), set(), []
    pool = [t for t in tasks if t["kept"]]
    rng.shuffle(pool)
    by = {}
    for t in pool:
        by.setdefault(t["model"], []).append(t)
    while len(out) < kept and any(by.values()):
        for m in sorted(by):
            while by[m]:
                t = by[m].pop()
                if t["doc"] not in used:
                    if len(out) < kept:
                        used.add(t["doc"])
                        out.append((t, "kept", t["final"]))
                    break
    faulty = [t for t in tasks if t["first"] and any(t["first"].values()) and t["doc"] not in used]
    rng.shuffle(faulty)
    for t in faulty:
        if t["doc"] not in used and planted:
            used.add(t["doc"])
            planted -= 1
            out.append((t, "planted", t["draft"]))
    rng.shuffle(out)
    return out


def pack():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = pick(read(DATA / "checked.jsonl"))
    key = {}
    for i, (t, group, text) in enumerate(rows):
        name = f"p{i + 1:02}"
        key[name] = dict(id=t["id"], group=group, model=t["model"], kind=t["kind"])
        sides = [t["human"], text]
        random.Random(name).shuffle(sides)
        (OUT / f"{name}.txt").write_text(f"=== TEXT 1 ===\n{sides[0]}\n\n=== TEXT 2 ===\n{sides[1]}\n")
    (OUT / "key.json").write_text(json.dumps(key, indent=1))
    print(len(key), Counter(k["group"] for k in key.values()), Counter(k["model"] for k in key.values()))


def score():
    key = json.loads((OUT / "key.json").read_text())
    got = {}
    for f in sorted(OUT.glob("verdict-*.json")):
        got.update(json.loads(f.read_text()))
    assert set(got) == set(key), set(key) ^ set(got)
    for group in ("kept", "planted"):
        names = [n for n in key if key[n]["group"] == group]
        same = [n for n in names if got[n]["same"]]
        print(group, f"{len(same)}/{len(names)} judged to make the same points", Counter(key[n]["model"] for n in names if not got[n]["same"]))
        for n in names:
            if not got[n]["same"]:
                print("  ", n, key[n]["model"], key[n]["kind"], got[n]["why"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=("pack", "score"))
    dict(pack=pack, score=score)[p.parse_args().stage]()
