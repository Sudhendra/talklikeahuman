"""Training examples in which the untouched Inkling really checks our best copy's rewrites. Rules: benchmarks/native/reason.md

run asks for one round of checks in a free Fireworks run, texts prepares EcoSlop, judge uses Astra, report picks one example per draft. Nothing here trains."""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import native_round as r1
import probe
from native_pairs import overlap
from native_prefer import reading
from talklikeahuman.core import read, save

RUN, ROUNDS, ENOUGH = Path("runs/reason"), 3, 300


def tries():
    """Each training draft's rewrites above the EcoSlop cut, the most human-sounding first."""
    info, fresh, line = {r["id"]: r for r in read(r1.OUT / "drafts.jsonl")}, r1.fresh(), r1.cut(29)
    seen, out = {r["code"]: r["pg41_logit"] for r in read(r1.RUN / "signal-scores.jsonl")}, defaultdict(list)
    for c in sorted(fresh, key=lambda c: (-seen[c], c)):
        d = info[fresh[c]["id"]]
        if d["held"]:
            raise ValueError("A held-out draft is among the training rewrites")
        if seen[c] >= line:
            out[d["id"]].append(dict(code=c, id=d["id"], genre=d["genre"], draft=d["draft"], first=fresh[c]["text"]))
    return out


def checked():
    """Every answer so far. A request that failed on the server's side does not count as asked."""
    return {r["id"]: r for f in sorted(RUN.glob("run*/checks.jsonl")) for r in read(f) if r["status"] in ("ok", "broken")}


def scores():
    path = RUN / "signal-scores.jsonl"
    return {r["code"]: r["pg41_logit"] for r in read(path)} if path.exists() else {}


def verdicts():
    path = RUN / "verdicts.jsonl"
    return {r["code"]: r["faithful"] for r in read(path)} if path.exists() else {}


def run(env):
    """One round: the next untried rewrite of every draft that has no kept example yet."""
    done, seen, said, line, todo = checked(), scores(), verdicts(), r1.cut(29), {}
    if any(r["status"] == "ok" and (c not in seen or (seen[c] >= line and c not in said)) for c, r in done.items()):
        raise SystemExit("Judge the last round first")
    for rows in tries().values():
        if not any(said.get(r["code"]) for r in rows):
            todo |= {r["code"]: r for r in [r for r in rows[:ROUNDS] if r["code"] not in done][:1]}
    print("to check", len(todo), flush=True)
    probe.RUN = RUN / f"run{len(list(RUN.glob('run*')))}"
    with r1.free_run(env, probe.RUN) as (codec, _, loop, _):
        prompts = {c: probe.SELF.replace("{draft}", r["draft"]).replace("{rewrite}", r["first"]) for c, r in todo.items()}
        probe.think(loop.sampler("base"), codec, loop, prompts, "low", "checks")


def texts():
    rows = [dict(code=c, text=r["text"]) for c, r in sorted(checked().items()) if r["status"] == "ok"]
    save(RUN / "signal-texts.jsonl", rows)
    print("fixed rewrites", len(rows), "scored", len(scores()), flush=True)


def judge(workers):
    """Astra reads what stayed above the cut. Whatever passes is read again and has to pass twice."""
    source, got, said, seen, line = {r["code"]: r for v in tries().values() for r in v}, checked(), verdicts(), scores(), r1.cut(29)
    todo = {c: dict(draft=source[c]["draft"], rewrite=r["text"]) for c, r in got.items() if r["status"] == "ok" and c not in said and seen.get(c, line - 1) >= line}
    first = reading(0, todo, workers)
    again = reading(1, {c: todo[c] for c, v in first.items() if v["faithful"]}, workers)
    with (RUN / "verdicts.jsonl").open("a") as f:
        for c, v in first.items():
            if not v["faithful"] or c in again:
                print(json.dumps(dict(code=c, faithful=v["faithful"] and again[c]["faithful"])), file=f)
    print("read", len(first), "of", len(todo), "passed once", len(again), "twice", sum(v["faithful"] for v in again.values()), flush=True)


def report():
    """One example per draft, the best by EcoSlop, with no kind above its share."""
    got, said, seen = checked(), verdicts(), scores()
    rows = [dict(r, thinking=got[r["code"]]["thinking"], final=got[r["code"]]["text"], tokens=got[r["code"]]["tokens"], signal=seen[r["code"]]) for v in tries().values() for r in v if said.get(r["code"])]
    best = {}
    for r in sorted(rows, key=lambda r: (-r["signal"], r["code"])):
        best.setdefault(r["id"], r)
    keep = r1.balance(list(best.values()))
    save(RUN / "examples.jsonl", keep)
    n = [c for c, r in got.items() if r["status"] == "ok"]
    print(dict(asked=len(got), finished=len(n), scored=sum(c in seen for c in n), above_cut=sum(seen.get(c, -99) >= r1.cut(29) for c in n), read=len(said), faithful=sum(said.values())))
    if keep:
        mean = lambda f: round(sum(map(f, keep)) / len(keep), 3)
        print(dict(examples=len(keep), enough=len(keep) >= ENOUGH, copied_first=mean(lambda r: overlap(r["first"], r["draft"])), copied_final=mean(lambda r: overlap(r["final"], r["draft"])), kept_words=mean(lambda r: overlap(r["final"], r["first"])), tokens=mean(lambda r: r["tokens"])), dict(Counter(r["genre"] for r in keep)))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["run", "texts", "judge", "report"])
    p.add_argument("--workers", type=int, default=20)
    p.add_argument("--env-file", type=Path)
    args = p.parse_args()
    dict(run=lambda: run(args.env_file), texts=texts, judge=lambda: judge(args.workers), report=report)[args.action]()
