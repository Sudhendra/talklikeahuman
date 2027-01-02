"""One model that writes, really checks and fixes in a single answer. Rules: benchmarks/native/one.md, and voice.md for the second run (--name voice)

prepare freezes the rows, trial times two updates and throws the copy away, train runs the free pass and rewrites the held-out drafts, judge and report score them."""

import argparse
import json
import random
import time
from pathlib import Path

import native_patch as old
import native_reason as reason
import native_round as r1
import native_train
from native_pairs import overlap
from talklikeahuman.core import digest, read
from talklikeahuman.train import patch

ONE = dict(rank=64, alpha=64, batch=16, lr=[5e-5, 5e-6], passes=1, seed=9, start="epoch1", weights=patch.REAL)
RULES = dict(finished=57, faithful=30, above_cut=20, both=12)
MOST, WAIT = 12000, 2700  # a full answer is about 6,000 tokens, far longer than before
# The second run adds our best copy's own rewrites as openings and counts corrected words like any other.
VOICE = dict(ONE, batch=32, own=dict(line=9.0, copied=0.15), weights=dict(patch.REAL, patched=1.0))


def use(name):
    """Settings of one run: its folder, its frozen plan, how often it is looked at, and the look that stops it if nothing is fixed."""
    global RUN, PLAN, TRAIN, EVERY, STOP
    RUN, PLAN = Path(f"runs/{name}"), Path(f"benchmarks/native/{name}.json")
    TRAIN, EVERY, STOP = dict(one=(ONE, 16, 32), voice=(VOICE, 24, 48))[name]


use("one")


def own(used):
    """Our best copy's unused rewrites that sound the most human and copy little. They hold its voice where the model now writes first."""
    found = (r for rs in reason.tries(TRAIN["own"]["line"]).values() for r in rs)
    return [r for r in found if r["code"] not in used and overlap(r["first"], r["draft"]) <= TRAIN["own"]["copied"]]


def rows(codec):
    """The examples that did not fail on Pangram, and one human-written text for each in the place of the first try."""
    key, labels = (json.loads((reason.RUN / f"{f}.json").read_text()) for f in ("key", "labels"))
    failed, out, long = {key[c]["code"] for c in key if labels[c] != "Human"}, [], 0
    examples = read(reason.RUN / "examples.jsonl")
    for r in examples:
        if r["code"] in failed:
            continue
        try:
            out.append(dict(kind="check", id=r["code"], draft=r["draft"], item=patch.checked(codec, r["draft"], r["first"], r["replies"], r["final"], TRAIN["weights"])))
        except ValueError as e:
            if "8192" not in str(e):
                raise
            long += 1
    pairs = [r for r in read(Path("data/native/tight/sft.jsonl")) if r["split"] == "train"]
    for n, r in enumerate(random.Random(TRAIN["seed"]).sample(pairs, min(len(pairs), len(out)))):
        out.append(dict(kind="voice", id=f"human{n}", draft=r["ai"], item=patch.opening(codec, r["ai"], r["human"])))
    if "own" in TRAIN:
        out += [dict(kind="own", id=r["code"], draft=r["draft"], item=patch.opening(codec, r["draft"], r["first"])) for r in own({r["code"] for r in examples})]
    return out, dict(failed_on_pangram=len(failed), too_long=long)


def load():
    from talklikeahuman.train.codec import Codec, batches

    codec, held = Codec(), [r for r in read(r1.OUT / "drafts.jsonl") if r["held"]]
    data, left_out = rows(codec)
    if {r["draft"] for r in data} & {r["draft"] for r in held}:
        raise ValueError("A held-out draft is in the training rows")
    steps = [[(r["item"], []) for r in b] for b in batches(data, TRAIN["batch"], lambda r: len(r["item"]), TRAIN["seed"])]
    kinds = {k: sum(r["kind"] == k for r in data) for k in dict.fromkeys(r["kind"] for r in data)}
    weight = {k: round(sum(sum(r["item"].weights) for r in data if r["kind"] == k)) for k in kinds}
    return steps, held, dict(rows=digest([[r["id"], list(r["item"].ids), list(r["item"].weights)] for r in data]), kinds=kinds, weight=weight, left_out=left_out, tokens=sum(len(r["item"]) for r in data), steps=len(steps), held=digest(held), train=TRAIN, rules=RULES, room=MOST)


def prepare():
    PLAN.write_text(json.dumps(load()[2], indent=2) + "\n")
    print(PLAN.read_text())


def trial(env):
    """Two timed updates on the longest step and three answers. Shows that the long rows fit. The copy is thrown away."""
    steps, held, _ = load()
    step, out = max(steps, key=lambda b: sum(len(t) for t, _ in b)), RUN / f"trial{len(list(RUN.glob('trial*')))}"
    with r1.free_run(env, out) as (codec, trainer, loop, _):
        trainer.load_state(native_train.saved(TRAIN["start"])[0]).result()
        for _ in range(2):
            start = time.time()
            old.teach(loop, [step], [[]], [5e-5])
            loop.log("timed", seconds=round(time.time() - start))
        start = time.time()
        old.write(loop.sampler("trial"), codec, loop, held[:3], "patched", patch.EFFORT, out, most=MOST, wait=WAIT)
        loop.log("timed", seconds=round(time.time() - start))


def train(env):
    from talklikeahuman.train.codec import cosine_lr

    steps, held, plan = load()
    if plan != json.loads(PLAN.read_text()):
        raise ValueError("Plan drift")
    out = RUN / "train"
    with r1.free_run(env, out) as (codec, trainer, loop, _):
        trainer.load_state(native_train.saved(TRAIN["start"])[0]).result()
        loop.log("loaded", source=TRAIN["start"], plan=digest(plan))

        def look(name):
            """Saves the copy, then ten answers, only to see whether the model checks itself yet. They are not judged and choose nothing."""
            (out / name).mkdir()
            old.write(loop.sampler(name), codec, loop, held[:10], "patched", patch.EFFORT, out / name, most=MOST, wait=WAIT)
            got = [r["thinking"] for r in read(out / name / "samples.jsonl")]
            seen = dict(checks=sum(patch.TURN in x for x in got), swaps=sum("FIND:" in x for x in got), second=sum(patch.AGAIN in x for x in got))
            loop.log("look", name=name, of=len(got), **seen)
            if name == f"patch-step{STOP}" and not seen["swaps"]:
                raise SystemExit(f"Stopped: no swaps in ten answers after {STOP} updates")

        rates = [cosine_lr(n, len(steps), *TRAIN["lr"], max(1, round(0.05 * len(steps)))) for n in range(1, len(steps) + 1)]
        old.teach(loop, steps, [[]] * len(steps), rates, look, every=EVERY)
        old.write(loop.sampler(RUN.name + "1"), codec, loop, held, "patched", patch.EFFORT, out, most=MOST, wait=WAIT)


def report(out):
    """The usual table, then the four rules."""
    old.report(out)
    (texts, _), votes, seen = old.answers(out), json.loads((out / "votes.json").read_text()), {r["code"]: r["pg41_logit"] for r in read(out / "signal-scores.jsonl")}
    mine = [c for c in texts if c.endswith("~1")]
    good, human = ({c for c in mine if sum(bool(v and v["faithful"]) for v in votes[c]) >= 2}, {c for c in mine if seen[c] >= r1.cut(29)})
    got = dict(finished=len(mine), faithful=len(good), above_cut=len(human), both=len(good & human))
    print("the rules of this run", {k: (got[k], v, got[k] >= v) for k, v in RULES.items()})


def pack(count=24, seed=43):
    """Random drafts with a faithful final answer, for the owner to scan: the hidden first try and the final text of each, mixed under neutral codes."""
    from race import cost

    folder, out = RUN / "upload", RUN / "train"
    if folder.exists():
        raise SystemExit(f"{folder} exists; not overwriting")
    (texts, _), votes = old.answers(out), json.loads((out / "votes.json").read_text())
    good = sorted(c[:-2] for c in texts if c.endswith("~1") and c[:-2] + "~2" in texts and sum(bool(v and v["faithful"]) for v in votes[c]) >= 2)
    draw = random.Random(seed)
    codes = [i + part for i in draw.sample(good, count) for part in ("~1", "~2")]
    key = {f"v{n:02}": dict(code=c, text=texts[c]["rewrite"]) for n, c in enumerate(draw.sample(codes, len(codes)), 1)}
    folder.mkdir()
    for c, r in key.items():
        (folder / f"{c}.txt").write_text(r["text"])
    (RUN / "key.json").write_text(json.dumps(key, indent=1))
    same = sum(texts[i[:-2] + "~1"]["rewrite"] == texts[i[:-2] + "~2"]["rewrite"] for i in codes) // 2
    print("drafts with a faithful answer", len(good), "files", len(key), "pairs with no change", same, "estimated credits", sum(cost(r["text"]) for r in key.values()))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["prepare", "trial", "train", "judge", "report", "pack"])
    p.add_argument("--name", choices=["one", "voice"], default="one")
    p.add_argument("--workers", type=int, default=20)
    p.add_argument("--env-file", type=Path)
    args = p.parse_args()
    use(args.name)
    dict(prepare=prepare, trial=lambda: trial(args.env_file), train=lambda: train(args.env_file), judge=lambda: old.judge(RUN / "train", args.workers), report=lambda: report(RUN / "train"), pack=pack)[args.action]()
