"""Our best copy writes, the untouched Inkling may only answer with exact swaps. Rules: benchmarks/native/swap.md

run does the checks in one free Fireworks run, the rest is the first checking test pointed at the new answers. Nothing here trains."""

import argparse
import difflib
import statistics
from collections import Counter
from pathlib import Path

import native_check as check
import native_reason
import native_round as r1
import probe
from talklikeahuman.core import read, save
from talklikeahuman.train import patch

RUN, TRIAL = Path("runs/swap"), 12
check.RUN, check.ARMS = RUN, ("first try", "one check", "two checks")
SWAP = (
    "Below is a draft and a rewrite of it. The rewrite should say exactly what the draft says in different words, but it may contain "
    "slips: a fact, amount, order of events, condition, speaker, degree of certainty or piece of advice that is lost, added or changed. "
    "First find every slip by checking each claim both ways. Different wording, a different order of paragraphs, a plainer style or an "
    "odd sentence is not a slip, so leave it alone.\n\n"
    "Then fix only the slips, each with the smallest swap that makes the meaning right. Return nothing but the swaps, in this form:\n\n"
    "FIND: words copied exactly from the rewrite\nREPLACE: the words to put there\n\n"
    "Rules for a swap: the words after FIND must be in the rewrite exactly once, so take in a neighbouring word if you have to. Keep it "
    "to a few words. To add something that was lost, find the words next to the gap and give them back with the addition. To remove "
    "something, leave REPLACE empty. Swaps must not overlap. Write the new words in the rewrite's own plain voice and do not bring back "
    "the draft's phrasing. If the rewrite has no slips, return only: No slips.\n\nDRAFT:\n{draft}\n\nREWRITE:\n{rewrite}"
)


def touched(a, b):
    """The share of words that differ between two texts."""
    a, b = a.split(), b.split()
    return 1 - sum(m.size for m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks()) / max(len(a), len(b), 1)


def ask(base, codec, loop, name, texts, drafts):
    """Inkling's swaps for each text, made by script. The raw reply is kept beside the result."""
    probe.think(base, codec, loop, {i: SWAP.replace("{draft}", drafts[i]).replace("{rewrite}", x) for i, x in sorted(texts.items())}, "low", name + " replies")
    rows = []
    for r in read(RUN / f"{name} replies.jsonl"):
        pairs = patch.swaps(r["text"]) if r["status"] == "ok" else None
        new, placed = patch.swapped(texts[r["id"]], pairs or [])
        rows.append(dict(id=r["id"], status="broken" if r["status"] == "ok" and pairs is None else r["status"], text=new, swaps=len(pairs or []), placed=placed, tokens=r["tokens"]))
    save(RUN / f"{name}.jsonl", rows)
    ok = [r for r in rows if r["status"] == "ok"]
    loop.log("swapped", name=name, status=dict(Counter(r["status"] for r in rows)), swaps=sum(r["swaps"] for r in ok), placed=sum(r["placed"] for r in ok), nothing_wrong=sum(not r["swaps"] for r in ok))
    return {r["id"]: r["text"] for r in ok}


def run(env):
    drafts, start = r1.sources(), {i: r["text"] for i, r in check.first().items()}
    trial = [v[0] for v in list(native_reason.tries().values())[:TRIAL]]
    probe.RUN = RUN
    with r1.free_run(env, RUN) as (codec, _, loop, _):
        base = loop.sampler("base")
        if len(ask(base, codec, loop, "trial", {r["id"]: r["first"] for r in trial}, drafts)) < 0.75 * TRIAL:
            raise SystemExit("Stopped: the format does not work yet")
        once = ask(base, codec, loop, "one check", start, drafts)
        ask(base, codec, loop, "two checks", once, drafts)


def report():
    check.report()
    start = {i: r["text"] for i, r in check.first().items()}
    for name in check.ARMS[1:]:
        rows = [r for r in read(RUN / f"{name}.jsonl") if r["status"] == "ok"]
        shares = [touched(start[r["id"]], r["text"]) for r in rows]
        print(name, dict(words_changed=round(statistics.median(shares), 3), most=round(max(shares), 3), untouched=sum(not x for x in shares), swaps=sum(r["swaps"] for r in rows), placed=sum(r["placed"] for r in rows)))
        if name == "one check":
            print("rule on words", statistics.median(shares) <= 0.08)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["run", "texts", "judge", "report", "pack"])
    p.add_argument("--workers", type=int, default=20)
    p.add_argument("--env-file", type=Path)
    args = p.parse_args()
    dict(run=lambda: run(args.env_file), texts=lambda: save(RUN / "signal-texts.jsonl", [dict(code=c, text=r["rewrite"]) for c, r in sorted(check.answers().items())]), judge=lambda: check.judge(args.workers), report=report, pack=lambda: check.pack(2, "s"))[args.action]()
