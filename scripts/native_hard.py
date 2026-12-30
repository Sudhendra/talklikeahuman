"""Hard training drafts: Astra invents the writing tasks, then writes them at high effort under the test drafts' instruction."""

import csv
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import native_drafts
from native_pairs import HEAD, ask, chunks
from native_tighten import guard
from talklikeahuman.core import save
from talklikeahuman.eval import grams, original30

OUT, EACH, ASKED = Path("data/native/hard"), 20, 30
TESTS = [Path("benchmarks/native/briefs.tsv"), Path("benchmarks/native/briefs2.tsv")]
GENRES = dict(
    opinion="an argument about an everyday public matter, dealing with one objection",
    advice="advice to a reader in a specific situation",
    howto="how to do a practical task, in prose",
    notice="an announcement from a club, school, shop, council or workplace to the people affected",
    review="a review of an invented product, place, book, show or service",
    personal="a first-person account of something small that happened",
    explainer="why or how something ordinary works",
    email="an email from one invented person to another with a definite purpose",
    work="a workplace text such as a project update, proposal, handover or lesson learned",
    culture="a short essay on an aspect of art, sport, food, language, music or customs",
)
BRIEF = HEAD + (
    "The JSON lists kinds of writing. For each, return {kind: [writing tasks]} with exactly the number of tasks asked for. A task is "
    "one or two plain sentences that tell a writer what to write, naming a specific subject and one or two things to include. "
    "Do not write the piece or supply its details. Make the subjects as different from each other as possible and avoid the first "
    "ideas that come to mind. Cover many settings, countries, ages and walks of life. No real living people, no brands, nothing "
    "that needs up-to-date facts.\n\n"
)
COMMON = set("write argue explain about their should with that from into what when where which would could have than them they this your some more most over after before without because while every other someone people review email advise describe tell include mention invented small local first".split())


def topic(text):
    return {w for w in re.findall(r"[a-z]{4,}", text.lower()) if w not in COMMON}


def briefs():
    """Ask for more than needed, then drop anything near a test brief or an earlier pick."""
    replies = ThreadPoolExecutor(10).map(
        lambda g: (g, ask("codex", "hardbrief", BRIEF + json.dumps({g: dict(kind=GENRES[g], tasks=ASKED)}), [g], lambda v: isinstance(v, list) and len(v) >= EACH)), GENRES
    )
    tests = [topic(r["brief"]) for f in TESTS for r in csv.DictReader(f.open(), delimiter="\t")]
    seen, rows, dropped = [], [], 0
    for g, reply in replies:
        kept = 0
        for text in reply[g]:
            t = topic(text)
            if any(len(t & x) >= 3 for x in tests) or any(len(t & x) >= 5 for x in seen):
                dropped += 1
            elif kept < EACH:
                kept += 1
                seen.append(t)
                rows.append(dict(id=f"h{len(rows):03}", genre=g, brief=text.strip()))
    print("briefs", len(rows), "dropped", dropped)
    return rows


def write(i, part):
    """Up to three tries for a reply that parses and covers every task. A broken reply is kept under another name."""
    for turn in range(3):
        try:
            got = native_drafts.astra(i, dict(part))
            if set(got) == {k for k, _ in part} and all(isinstance(v, str) for v in got.values()):
                return got
        except json.JSONDecodeError:
            pass
        (OUT / f"astra-{i}.raw").rename(OUT / f"astra-{i}.broken{turn}")
        print("asking again for part", i, flush=True)
    raise SystemExit(f"Part {i} failed three times")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    guard()
    rows = briefs()
    native_drafts.OUT = OUT
    # Five different genres to a request, as in the tests.
    order = [r for k in range(EACH) for r in rows if int(r["id"][1:]) % EACH == k]
    parts = chunks([(r["id"], r["brief"] + " " + native_drafts.RULE) for r in order], 5)
    with ThreadPoolExecutor(10) as pool:
        texts = {k: v.strip() for part in pool.map(lambda i: write(i, parts[i]), range(len(parts))) for k, v in part.items()}
    held = [r["draft"] for f in ("train", "test2") for r in map(json.loads, open(f"data/native/{f}/drafts.jsonl"))] + [r["draft"] for r in original30()]
    tests = set().union(*map(grams, held))
    out = [dict(r, draft=texts[r["id"]]) for r in rows if len(grams(texts[r["id"]]) & tests) <= 3]
    save(OUT / "drafts.jsonl", out)
    n = sorted(len(r["draft"].split()) for r in out)
    print("drafts", len(out), "words", n[0], n[len(n) // 2], n[-1])
    guard()


if __name__ == "__main__":
    main()
