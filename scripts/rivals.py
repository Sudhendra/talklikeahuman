"""How often do another humanizer's published rewrites keep the meaning, by the same Astra reading our own rewrites get?

Uses the public test behind labs.slashy.com/prose, which already carries Pangram labels. Nothing is generated or scanned.
"""

import json
import random
from collections import Counter
from pathlib import Path
from statistics import median

from native_judge import JUDGE, REPEATS, points, shaped
from native_pairs import ask, chunks, overlap, pack, run
from native_tighten import guard

SOURCE, OUT = Path("data/prose-test.json"), Path("runs/rivals/prose.json")
ARMS = ("prose", "claude-opus-5.5")  # the second is a check that the reading can be passed


def main():
    rows = json.loads(SOURCE.read_text())["items"]
    names = [f"{a}|{r['id']}" for a in ARMS for r in rows]
    codes = dict(zip(random.Random(0).sample([f"v{i:03d}" for i in range(len(names))], len(names)), names))
    text = {r["id"]: r for r in rows}
    items = {}
    for c, n in codes.items():
        arm, i = n.split("|")
        items[c] = dict(draft=text[i]["draft"], rewrite=text[i]["replies"][arm]["text"])
    if not OUT.exists():
        guard()
        jobs = []
        for k in range(REPEATS):
            for arm in ARMS:
                mine = sorted(c for c in codes if codes[c].startswith(arm))
                for b in chunks(random.Random(k).sample(mine, len(mine)), 4):
                    jobs.append(lambda b=b, k=k: (k, ask("codex", f"rival{k}", pack(JUDGE, {c: items[c] for c in b}), b, shaped)))
        got = {c: [None] * REPEATS for c in codes}
        for k, reply in run(jobs):
            for c, v in (reply or {}).items():
                got[c][k] = v
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(dict(codes=codes, readings=got), indent=1))
        guard()
    saved = json.loads(OUT.read_text())
    print("missing readings", sum(v is None for r in saved["readings"].values() for v in r))
    for arm in ARMS:
        mine = [c for c, n in saved["codes"].items() if n.startswith(arm)]
        label = {c: text[saved["codes"][c].split("|")[1]]["replies"][arm]["pangram"] for c in mine}
        kept = [c for c in mine if points(saved["readings"][c])[0] >= 2]
        human = [c for c in mine if label[c].lower() == "human"]
        print(arm, dict(rewrites=len(mine), human=len(human), kept_meaning=len(kept), both=len(set(kept) & set(human)),
              copied=round(median(overlap(items[c]["draft"], items[c]["rewrite"]) for c in mine), 3),
              clear_changes=dict(sorted(Counter(median(sum(d["size"] == "clear" for d in r["differences"]) for r in saved["readings"][c] if r) for c in mine).items()))))


if __name__ == "__main__":
    main()
