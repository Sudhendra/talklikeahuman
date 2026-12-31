"""Round 1 of learning from passes: new hard drafts, eight rewrites each, one light pass on those that pass. Rules: benchmarks/native/round1.md."""

import argparse
import csv
import json
import random
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import native_drafts
import native_hard
from native_hard import BRIEF, GENRES, TESTS, topic
from native_pairs import ask, chunks
from native_tighten import guard
from talklikeahuman.core import read, save
from talklikeahuman.eval import grams, original30

OUT = Path("data/native/round1")
EACH, HELD = 100, 6
# Five requests per kind. Each leans on another corner of life, so they do not all bring the same ideas.
LENSES = (
    "home, family, neighbours, food and money",
    "work, trades, farms, factories, shops and offices",
    "schools, clubs, sport, hobbies, faith groups and volunteering",
    "travel, transport, streets, weather, animals, plants and the outdoors",
    "health, ageing, tools, machines, language, history, arts and crafts",
)


def briefs(workers):
    """Ask for more than needed, then drop anything near a test brief, an earlier hard brief or an earlier pick."""
    jobs = [(g, k) for k in range(len(LENSES)) for g in GENRES]

    def one(job):
        g, k = job
        prompt = BRIEF + f"Draw the subjects from this side of life: {LENSES[k]}.\n\n" + json.dumps({g: dict(kind=GENRES[g], tasks=35)})
        return g, (ask("codex", f"round1brief{k}", prompt, [g], lambda v: isinstance(v, list) and len(v) >= 20) or {g: []})[g]

    with ThreadPoolExecutor(workers) as pool:
        replies = list(pool.map(one, jobs))
    tests = [topic(r["brief"]) for f in TESTS for r in csv.DictReader(f.open(), delimiter="\t")]
    seen = [topic(r["brief"]) for r in read(native_hard.OUT / "drafts.jsonl")]
    fine, dropped = {g: [[] for _ in LENSES] for g in GENRES}, 0
    for n, (g, tasks) in enumerate(replies):
        for text in tasks:
            t = topic(text)
            if any(len(t & x) >= 3 for x in tests) or any(len(t & x) >= 5 for x in seen):
                dropped += 1
            else:
                seen.append(t)
                fine[g][n // len(GENRES)].append(text.strip())
    rows = []
    for g, by_lens in fine.items():
        # Take turns between the lenses, so none is cut off by the limit.
        turns = [x[i] for i in range(max(map(len, by_lens))) for x in by_lens if len(x) > i][:EACH]
        rows += [dict(genre=g, brief=b) for b in turns]
    rows = [dict(id=f"j{n:04}", **r) for n, r in enumerate(rows)]
    print("briefs", len(rows), "dropped", dropped, dict(Counter(r["genre"] for r in rows)), flush=True)
    return rows


def drafts(workers):
    OUT.mkdir(parents=True, exist_ok=True)
    guard()
    if not (OUT / "briefs.jsonl").exists():
        save(OUT / "briefs.jsonl", briefs(workers))
    rows = read(OUT / "briefs.jsonl")
    native_drafts.OUT = native_hard.OUT = OUT
    # Different kinds in a request, as in the tests.
    order = sorted(rows, key=lambda r: (int(r["id"][1:]) % EACH, r["id"]))
    parts, texts = chunks([(r["id"], r["brief"] + " " + native_drafts.RULE) for r in order], 5), {}

    def one(i):
        try:
            return native_hard.write(i, parts[i])
        except (SystemExit, OSError, native_drafts.subprocess.SubprocessError) as e:
            print("part", i, "failed", type(e).__name__, flush=True)  # rerun to try it again
            return {}

    for some in chunks(range(len(parts)), 50):
        guard()
        with ThreadPoolExecutor(workers) as pool:
            for got in pool.map(one, some):
                texts.update({k: v.strip() for k, v in got.items()})
        print("written", len(texts), flush=True)
    held = [r["draft"] for f in ("train", "test2") for r in read(Path(f"data/native/{f}/drafts.jsonl"))] + [r["draft"] for r in original30()]
    tests = set().union(*map(grams, held))
    out = [dict(r, draft=texts[r["id"]]) for r in rows if r["id"] in texts and len(grams(texts[r["id"]]) & tests) <= 3]
    rng, test = random.Random(1), set()
    for g in GENRES:
        test |= set(rng.sample([r["id"] for r in out if r["genre"] == g], HELD))
    save(OUT / "drafts.jsonl", [dict(r, held=r["id"] in test) for r in out])
    n = sorted(len(r["draft"].split()) for r in out)
    print("drafts", len(out), "of", len(rows), "held out", len(test), "words", n[0], n[len(n) // 2], n[-1])
    guard()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["drafts"])
    p.add_argument("--workers", type=int, default=16)
    args = p.parse_args()
    dict(drafts=lambda: drafts(args.workers))[args.action]()
