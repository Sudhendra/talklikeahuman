"""Our best copy writes, the untouched Inkling checks and fixes. Rules: benchmarks/native/check.md

run does the checks in one free Fireworks run, judge uses Astra and prepares EcoSlop, report prints. Nothing here trains."""

import argparse
import json
import random
from pathlib import Path

import native_round as r1
import probe
from native_pairs import overlap
from native_prefer import reading
from talklikeahuman.core import read, save

RUN = Path("runs/check")
ARMS = ("first try", "one check", "two checks", "long check")
RULES = dict(finished=57, faithful=24, above_cut=20, both=12)


def first():
    """The rewrites our best copy wrote for the held-out drafts in round 1, with Astra's votes and EcoSlop's scores from then."""
    rows = read(r1.RUN / "train/samples.jsonl")
    votes, scores = json.loads((r1.RUN / "check.json").read_text())["votes"], {r["code"]: r["pg41_logit"] for r in read(r1.RUN / "check-scores.jsonl")}
    rng = random.Random(5)
    flip = {i: rng.random() < 0.5 for i in sorted({r["id"] for r in rows})}  # the slots native_round.check() used
    return {r["id"]: dict(text=r["text"], faithful=votes[f"{r['id']}~{int(flip[r['id']])}"] >= 2, signal=scores[f"before~{r['id']}"]) for r in rows if r["condition"] == "before"}


def run(env):
    drafts, start = r1.sources(), {i: r["text"] for i, r in first().items()}
    probe.RUN = RUN

    def prompts(texts):
        return {i: probe.SELF.replace("{draft}", drafts[i]).replace("{rewrite}", x) for i, x in sorted(texts.items())}

    with r1.free_run(env, RUN) as (codec, _, loop, _):
        base = loop.sampler("base")
        probe.think(base, codec, loop, prompts(start), "low", "one check")
        probe.think(base, codec, loop, prompts({r["id"]: r["text"] for r in read(RUN / "one check.jsonl") if r["status"] == "ok"}), "low", "two checks")
        probe.think(base, codec, loop, prompts(start), "medium", "long check", most=16000)


def answers():
    """Every finished text by a code the reader cannot decode."""
    drafts, texts = r1.sources(), {}
    for slot, name in enumerate(ARMS[1:], 1):
        for r in read(RUN / f"{name}.jsonl") if (RUN / f"{name}.jsonl").exists() else []:
            if r["status"] not in ("ok", "broken"):
                raise ValueError("A request failed on the server's side; ask it again before judging")
            if r["status"] == "ok":
                texts[f"{r['id']}~{slot}"] = dict(draft=drafts[r["id"]], rewrite=r["text"])
    return texts


def judge(workers):
    """Two Astra readings of each text, a third where they disagree, two votes to pass. One version at a time, so a finished one can be judged while the next is written."""
    texts, votes = answers(), {}
    for slot in sorted({c[-1] for c in texts}):
        todo = {c: r for c, r in texts.items() if c[-1] == slot}
        got = [reading(k, todo, workers) for k in (0, 1)]
        split = {c: todo[c] for c in todo if len({bool(g.get(c, {}).get("faithful")) for g in got}) == 2}
        got.append(reading(2, split, workers) if split else {})
        votes |= {c: [g.get(c) for g in got] for c in todo}
    (RUN / "votes.json").write_text(json.dumps(votes))


def report():
    texts, votes, start = answers(), json.loads((RUN / "votes.json").read_text()), first()
    seen, line, drafts = {r["code"]: r["pg41_logit"] for r in read(RUN / "signal-scores.jsonl")}, r1.cut(29), r1.sources()
    print(ARMS[0], dict(finished=len(start), faithful=sum(r["faithful"] for r in start.values()), above_cut=sum(r["signal"] >= line for r in start.values()), both=sum(r["faithful"] and r["signal"] >= line for r in start.values())))
    for slot, name in enumerate(ARMS[1:], 1):
        mine = {c[:-2]: c for c in texts if c.endswith(f"~{slot}")}
        if not mine:
            continue
        good = {i for i, c in mine.items() if sum(bool(v and v["faithful"]) for v in votes[c]) >= 2}
        human = {i for i, c in mine.items() if seen[c] >= line}
        row = dict(finished=len(mine), faithful=len(good), above_cut=len(human), both=len(good & human))
        was = {i for i, r in start.items() if r["faithful"]}
        print(name, row, dict(saved=len(good - was), broke=len(was - good), copied=round(sum(overlap(texts[c]["rewrite"], drafts[i]) for i, c in mine.items()) / len(mine), 3), kept_words=round(sum(overlap(texts[c]["rewrite"], start[i]["text"]) for i, c in mine.items()) / len(mine), 3)))
        if name == "one check":
            print("rules", {k: row[k] >= v for k, v in RULES.items()})


def pack(slot=1, mark="c"):
    """Files for the owner: one version's rewrites that are faithful and above the EcoSlop cut, under neutral codes."""
    from race import cost

    folder = RUN / "upload"
    if folder.exists():
        raise SystemExit(f"{folder} exists; not overwriting")
    texts, votes, seen = answers(), json.loads((RUN / "votes.json").read_text()), {r["code"]: r["pg41_logit"] for r in read(RUN / "signal-scores.jsonl")}
    good = sorted(c for c in texts if c.endswith(f"~{slot}") and sum(bool(v and v["faithful"]) for v in votes[c]) >= 2 and seen[c] >= r1.cut(29))
    random.Random(31).shuffle(good)
    key = {f"{mark}{n:02}": dict(id=c[:-2], text=texts[c]["rewrite"]) for n, c in enumerate(good, 1)}
    folder.mkdir()
    for c, r in key.items():
        (folder / f"{c}.txt").write_text(r["text"])
    (RUN / "key.json").write_text(json.dumps(key, indent=1))
    print("files", len(key), "estimated credits", sum(cost(r["text"]) for r in key.values()))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["run", "texts", "judge", "report", "pack"])
    p.add_argument("--workers", type=int, default=20)
    p.add_argument("--env-file", type=Path)
    args = p.parse_args()
    dict(run=lambda: run(args.env_file), texts=lambda: save(RUN / "signal-texts.jsonl", [dict(code=c, text=r["rewrite"]) for c, r in sorted(answers().items())]), judge=lambda: judge(args.workers), report=report, pack=pack)[args.action]()
