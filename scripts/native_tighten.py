"""Second, stricter pass over built pairs: list every shift in meaning, fix the AI side, and drop what still differs.

The human text never changes. Astra does all the work here because the Gemini weekly limit is nearly used up.
"""

import argparse
import json
import random
import subprocess
import threading
from collections import Counter
from pathlib import Path
from statistics import median

from native_pairs import CAP, HEAD, ask, chunks, overlap, pack, run
from native_train import FILES
from talklikeahuman.core import read, save

OUT = Path("data/native/tight")
ROUNDS, SLIGHT = 2, 2
LIMIT = 85  # stop at this percentage of the weekly Codex plan, before paid credits could be used. The owner raised it from 70 on December 31, 2026
STRICT = HEAD + (
    "Each item has text A and text B, which must make exactly the same points in different words. For each item, first go through "
    "A sentence by sentence and find where B says it. Then go through B sentence by sentence and find where A says it. "
    "Return {id: [differences]}, where each difference is {\"a\": what A says, as a plain note, \"b\": what B says or \"nothing\", "
    "\"fix\": a short instruction for changing B, \"size\": \"clear\" or \"slight\"}.\n"
    "size is clear if a careful reader comparing the two would say the claim is different, lost or new, and slight if only a "
    "nuance moved. When unsure, choose clear.\n"
    "List every shift in meaning, however small: a lost or added detail, example, reason, hedge or aside; a changed amount, name, "
    "date, order, cause, condition, comparison, speaker, viewpoint, stance or tense that alters the claim; a stronger or weaker "
    "degree of certainty, frequency or feeling; a contrast turned into a cause; 'began to realize' turned into 'realized'. "
    "Do not list wording, sentence order, paragraphing, tone or rhythm when the claim is the same, and do not ask B to sound more like A. "
    "Write notes and fixes in your own plain words, never copying four or more words in a row from A except names, amounts and quotations. "
    "Use an empty list when every claim matches.\n\n"
)
MEND = HEAD + (
    "Each item is a draft with a list of fixes. Return {id: the full corrected draft with paragraph breaks as \\n\\n}. Apply every fix "
    "in the draft's own style and leave every other sentence exactly as it is. Add nothing beyond the fixes.\n\n"
)


def used():
    """Percentage of the weekly Codex plan already used, read without spending any of it."""
    p = subprocess.Popen(["codex", "app-server"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    timer = threading.Timer(40, p.kill)
    timer.start()
    try:
        for message in (
            dict(id=1, method="initialize", params=dict(clientInfo=dict(name="cli", version="1"))),
            dict(method="initialized"),
            dict(id=2, method="account/rateLimits/read"),
        ):
            p.stdin.write(json.dumps(message) + "\n")
            p.stdin.flush()
        for line in p.stdout:
            got = json.loads(line)
            if got.get("id") == 2:
                limits = got["result"]["rateLimits"]
                return max(w["usedPercent"] for w in (limits["primary"], limits["secondary"]) if w)
        raise RuntimeError("Could not read the Codex plan limit")
    finally:
        timer.cancel()
        p.kill()


def guard():
    now = used()
    print("codex weekly plan used", now, flush=True)
    if now >= LIMIT:
        raise SystemExit(f"Stopped: {now}% of the weekly Codex plan is used")


def passes(found):
    """No clear shift and at most two slight ones. A missing check never passes."""
    return found is not None and len(found) <= SLIGHT and all(d["size"] == "slight" for d in found)


def shaped(v):
    return isinstance(v, list) and all(isinstance(d, dict) and {"a", "b", "fix", "size"} <= set(d) and d["size"] in ("clear", "slight") for d in v)


def stage(name, prompt, items, size, valid, workers):
    """Run one stage in slices, so the plan limit is read again before each slice."""
    got, parts = {}, chunks(list(items.items()), size)
    for part in chunks(parts, 40):
        guard()
        jobs = [lambda p=p: ask("codex", name, pack(prompt, dict(p)), [k for k, _ in p], valid) for p in part]
        replies = run(jobs, workers)
        if sum(r is None for r in replies) > 0.25 * len(replies) + 1:
            raise SystemExit(f"Stopped: {name} calls are failing")
        for r in replies:
            got.update(r or {})
    return got


def tighten(pairs, workers):
    """Every shift is repaired, even slight ones. Every pair keeps its history. A pair is kept only when its last check passes."""
    state = {p["id"]: dict(p, before=p["ai"], checks=[]) for p in pairs}
    open_ids = list(state)
    for turn in range(ROUNDS + 1):
        found = stage(f"strict{turn}", STRICT, {i: dict(A=state[i]["human"], B=state[i]["ai"]) for i in open_ids}, 4, shaped, workers)
        for i in open_ids:
            state[i]["checks"].append(found.get(i))
        open_ids = [i for i in open_ids if found.get(i)]
        print("round", turn, "still differ", len(open_ids), "unchecked", sum(s["checks"][-1] is None for s in state.values()), flush=True)
        if turn == ROUNDS or not open_ids:
            break
        fixed = stage(f"mend{turn}", MEND, {i: dict(draft=state[i]["ai"], fixes=[d["fix"] for d in found[i]]) for i in open_ids}, 5, lambda v: isinstance(v, str) and len(v.split()) > 60, workers)
        open_ids = [i for i in open_ids if i in fixed]
        for i in open_ids:
            state[i]["ai"] = fixed[i].strip()
    for s in state.values():
        s["overlap"] = overlap(s["ai"], s["human"])
        s["clean"] = passes(s["checks"][-1])
        s["kept"] = s["clean"] and s["overlap"] <= CAP
    return list(state.values())


def report(rows):
    kept = [r for r in rows if r["kept"]]
    first = [len(r["checks"][0]) for r in rows if r["checks"][0] is not None]
    print(f"pairs {len(rows)}, kept {len(kept)}, over the cap {sum(r['clean'] and not r['kept'] for r in rows)}")
    print(f"first check: {sum(first) / len(first):.1f} shifts per pair, {sum(n == 0 for n in first)} pairs with none")
    print("kept unchanged", sum(r["ai"] == r["before"] for r in kept), "by drafter", Counter(r["model"] for r in kept), "by kind", Counter(r["kind"] for r in kept))
    if kept:
        print(f"overlap median {median(r['overlap'] for r in kept):.3f}, was {median(overlap(r['before'], r['human']) for r in kept):.3f}")


def pack_audit(name, count=40, reviewers=4, seed=40):
    """Old and tightened versions of random kept pairs, side by side under neutral codes."""
    folder = Path("runs/native") / f"audit-tight-{name}"
    folder.mkdir(parents=True)
    rng = random.Random(seed)
    rows = rng.sample([r for r in read(OUT / f"{name}.jsonl") if r["kept"]], count)
    key, parts = {}, [[] for _ in range(reviewers)]
    for i, r in enumerate(rows):
        versions = [("old", r["before"]), ("tight", r["ai"])]
        rng.shuffle(versions)
        body = [f"# SOURCE {i + 1}\n\n{r['human']}"]
        for letter, (label, text) in zip("xy", versions):
            code = f"{letter}{i + 1:02}"
            key[code] = dict(id=r["id"], version=label, model=r["model"])
            body.append(f"## VERSION {code}\n\n{text}")
        parts[i % reviewers].append("\n\n".join(body))
    for i, part in enumerate(parts, 1):
        (folder / f"part{i}.md").write_text("\n\n".join(part) + "\n")
    (folder / "key.json").write_text(json.dumps(key, indent=1))
    print(folder, len(key), "unchanged pairs", sum(r["ai"] == r["before"] for r in rows))


def score_audit(name):
    folder = Path("runs/native") / f"audit-tight-{name}"
    key, got = json.loads((folder / "key.json").read_text()), {}
    for f in sorted(folder.glob("verdict*.json")):
        got.update(json.loads(f.read_text()))
    if set(got) != set(key):
        raise SystemExit(f"Verdicts do not match: {sorted(set(got) ^ set(key))}")
    out = {}
    for v in ("old", "tight"):
        rows = [got[c] for c in key if key[c]["version"] == v]
        out[v] = dict(material=sum(len(r["material"]) for r in rows), minor=sum(len(r["minor"]) for r in rows), clean=sum(not r["material"] for r in rows))
    total = {v: out[v]["material"] + out[v]["minor"] for v in out}
    ok = total["tight"] <= total["old"] / 2 and out["tight"]["material"] <= out["old"]["material"] and out["tight"]["clean"] >= 36
    print(json.dumps(dict(out, passed=ok), indent=1))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("name", help="output name under data/native/tight")
    p.add_argument("--sample", type=int, help="only this many random pairs")
    p.add_argument("--workers", type=int, default=10)
    p.add_argument("--audit", choices=["pack", "score"])
    args = p.parse_args()
    if args.audit:
        return dict(pack=pack_audit, score=score_audit)[args.audit](args.name)
    pairs = [r for f in FILES for r in read(f)]
    if args.sample:
        pairs = random.Random(1231).sample(pairs, args.sample)
    rows = tighten(pairs, args.workers)
    OUT.mkdir(parents=True, exist_ok=True)
    save(OUT / f"{args.name}.jsonl", rows)
    report(rows)
    guard()


if __name__ == "__main__":
    main()
