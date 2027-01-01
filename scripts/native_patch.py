"""Teach the model to write, check and patch inside one request. Plan: reports/review2/README.md

pick chooses near misses, fix has Astra patch them, prepare freezes the rows, train runs the free pass, smoke only proves the loss works,
judge and report score the held-out drafts."""

import argparse
import json
import random
from collections import Counter, deque
from pathlib import Path

import native_round as r1
import native_train
import probe
from native_pairs import chunks, overlap
from native_prefer import reading
from native_tighten import guard
from talklikeahuman.core import digest, read, save
from talklikeahuman.train import patch

ARMS = ("one-shot", "patched", "first try")
RUN, PLAN = Path("runs/patch"), Path("benchmarks/native/patch.json")
TARGET, CLEAN_SHARE, SLICE = 400, 0.2, 80
TRAIN = dict(rank=64, alpha=64, batch=16, lr=[5e-5, 5e-6], passes=1, seed=8, start="epoch1", beta=0.4, guard=5.0, strength=2.0, weights=patch.WEIGHTS)


def pick():
    """One near miss per draft, the one EcoSlop likes best, with no kind above 15%. Those already used in the fix test stay out."""
    used = {r["id"] for r in read("runs/probe/items.jsonl")}
    best = {}
    for r in sorted(probe.near_misses(), key=lambda r: (-r["signal"], r["id"])):
        if r["id"] not in used:
            best.setdefault(r["source"], r)
    by_kind = {}
    for r in best.values():
        by_kind.setdefault(r["genre"], []).append(r)
    top = round(r1.SHARE * TARGET)
    rows = [r for v in by_kind.values() for r in v[:top]]
    rows = sorted(rows, key=lambda r: -r["signal"])[:TARGET]
    RUN.mkdir(exist_ok=True)
    save(RUN / "items.jsonl", rows)
    print("drafts with a near miss", len(best), "picked", len(rows), dict(Counter(r["genre"] for r in rows)))


def fix(workers):
    """The same two rounds of small fixes as in the test. In mixed slices, each finished on its own, so the Astra limit can stop it at any point."""
    order = random.Random(TRAIN["seed"]).sample(read(RUN / "items.jsonl"), len(read(RUN / "items.jsonl")))
    for n, part in enumerate(chunks(order, SLICE)):
        probe.RUN = RUN / f"part{n}"
        if (probe.RUN / "final.jsonl").exists():
            continue
        probe.RUN.mkdir(exist_ok=True)
        save(probe.RUN / "items.jsonl", part)
        probe.mend(workers)
        probe.judge(workers)
        probe.again(workers)
        print("slice", n, "faithful", sum(r["faithful"] for r in read(probe.RUN / "final.jsonl")), "of", len(part), flush=True)
    guard()


def longest(readings):
    """One reading's clear differences, from the reading that found the most. A union would repeat the same slip in other words."""
    return max(([d for d in r["differences"] if d["size"] == "clear"] for r in readings if r), key=len, default=[])


def rows(runs):
    """A rewrite with slips, the slips and the fixed text. Rewrites Astra passed twice are added with an empty list, so the model learns to leave good text alone."""
    out = []
    for run in runs:
        votes, final = json.loads((run / "votes.json").read_text()), {r["id"]: r for r in read(run / "final.jsonl")}
        for r in read(run / "items.jsonl"):
            if r["group"] == "near" and r["id"] in final and final[r["id"]]["faithful"]:
                first_fix = votes.get(r["id"] + "~0") or []
                more = longest(first_fix) if sum(bool(v and v["faithful"]) for v in first_fix) < 2 else []
                out.append(dict(id=r["id"], draft=r["draft"], first=r["rewrite"], slips=r["found"] + more, final=final[r["id"]]["text"]))
    line, near = r1.cut(29), len(out)
    good = [r for r in read(r1.RUN / "good.jsonl") if r["signal"] >= line]
    for r in random.Random(TRAIN["seed"]).sample(good, min(len(good), round(near * CLEAN_SHARE / (1 - CLEAN_SHARE)))):
        out.append(dict(id=r["code"], draft=r["draft"], first=r["text"], slips=[], final=r["text"]))
    return out


def finished():
    return sorted(p.parent for p in RUN.glob("part*/final.jsonl"))


def load(runs):
    from talklikeahuman.train.codec import Codec, batches

    codec, data, held = Codec(), rows(runs), [r for r in read(r1.OUT / "drafts.jsonl") if r["held"]]
    if {r["draft"] for r in data} & {r["draft"] for r in held}:
        raise ValueError("A held-out draft is in the training rows")
    coded = [(patch.trajectory(codec, r["draft"], r["first"], r["slips"], r["final"]), patch.contrasts(codec, r["draft"], r["first"], r["final"])) for r in data]
    steps = list(batches(coded, TRAIN["batch"], lambda x: len(x[0]), TRAIN["seed"]))
    report = dict(rows=digest(data), kinds=dict(slips=sum(bool(r["slips"]) for r in data), clean=sum(not r["slips"] for r in data)), contrasts=sum(len(c) for _, c in coded), steps=len(steps), train=TRAIN)
    return steps, held, report


def totals(out, items):
    """The summed log-probability of the weighted words."""
    got = []
    for item, seq in zip(out.loss_fn_outputs, items, strict=True):
        lp = item["logprobs"].to_numpy().reshape(-1)
        if len(lp) != len(seq) - 1:
            raise ValueError("missing target log probabilities")
        got.append(float((lp * [bool(w) for w in seq.weights[1:]]).sum()))
    return got


def flat(batch, most=48):
    """Right, wrong, right, wrong. A long batch is cut to whole pairs."""
    return [x for _, pairs in batch for pair in pairs for x in pair][: 2 * most]


def references(loop, steps):
    """How likely the starting copy finds the right and the wrong words. Measured once, before any update."""
    sent = [loop.trainer.forward([x.datum(loop.sdk) for x in flat(b)], "cross_entropy") if flat(b) else None for b in steps]
    return [totals(f.result(), flat(b)) if f else [] for f, b in zip(sent, steps, strict=True)]


def teach(loop, steps, refs, rates, look=lambda name: None, every=8):
    """Each step adds both parts of the loss, then moves once. The voice and fact parts go through the built-in loss with a weight per word."""
    for n, (batch, ref, rate) in enumerate(zip(steps, refs, rates, strict=True), 1):
        main, items, seen = loop.trainer.forward_backward([t.datum(loop.sdk) for t, _ in batch], "cross_entropy"), flat(batch), {}
        if items:

            def custom(_, logps):
                loss, m = patch.contrast_loss(logps, items, ref, TRAIN["beta"], TRAIN["guard"])
                seen.update(m)
                # The built-in loss is a sum over words, so this one is a sum over changes.
                return loss * TRAIN["strength"] * len(items) / 2 / TRAIN["beta"], m

            loop.trainer.forward_backward_custom([x.datum(loop.sdk) for x in items], custom).result()
        metrics = getattr(main.result(), "metrics", None) or {}
        loop.submit_step(rate).result()
        loop.log("patch", step=n, of=len(steps), lr=rate, loss=metrics.get("loss:sum"), weight=sum(sum(t.weights) for t, _ in batch), pairs=len(items) // 2, **seen)
        if n % every == 0 and n < len(steps):
            look(f"patch-step{n}")


def write(sampler, codec, loop, drafts, name, effort, out, most=3000, temperature=1.0, wait=600):
    """One answer per draft. With thinking on, the first rewrite and the slip list are saved beside it."""
    import fireworks.training.sdk as sdk

    from talklikeahuman.data import instruction
    from talklikeahuman.train.rollout import STOP

    done, pending = [], deque()

    def collect():
        r, seed, request = pending.popleft()
        try:
            (seq,) = request.result(timeout=wait).sequences
            text, hidden = patch.answer(codec.tok.decode(list(seq.tokens), skip_special_tokens=False))
            status = "truncated" if seq.stop_reason != "stop" else "ok" if text else "invalid"
        except Exception as e:
            text, hidden, status = "", "", "infra:" + type(e).__name__
        done.append(dict(condition=name, id=r["id"], seed=seed, status=status, text=text, thinking=hidden))

    for seed, r in enumerate(drafts):
        if seed % 20 == 0:
            loop.active()
        ids = codec.tok.encode(patch.render(codec, instruction(r["draft"]), True, effort), add_special_tokens=False).ids
        params = sdk.SamplingParams(max_tokens=most, temperature=temperature, top_p=0.95, seed=seed + 100000, stop=[STOP])
        pending.append((r, seed, sampler.sample(prompt=sdk.ModelInput.from_ints(ids), num_samples=1, sampling_params=params)))
        if len(pending) >= 60:
            collect()
    while pending:
        collect()
    with (out / "samples.jsonl").open("a") as f:
        for row in done:
            print(json.dumps(row, ensure_ascii=False), file=f)
    loop.log("sampled", condition=name, status=dict(Counter(r["status"] for r in done)))


def smoke(env):
    """Three updates on one batch from the fix test, then ten rewrites. Shows that the loss runs and the format is learnable. The copy is thrown away."""
    steps, held, _ = load([Path("runs/probe")])
    out = RUN / f"smoke{len(list(RUN.glob('smoke*')))}"
    with r1.free_run(env, out) as (codec, trainer, loop, _):
        trainer.load_state(native_train.saved(TRAIN["start"])[0]).result()
        refs = references(loop, steps[:1])
        teach(loop, steps[:1] * 3, refs * 3, [5e-5] * 3)
        sampler = loop.sampler("smoke")
        write(sampler, codec, loop, held[:10], "patched", patch.EFFORT, out)


def prepare():
    PLAN.write_text(json.dumps(load(finished())[2], indent=2) + "\n")
    print(PLAN.read_text())


def train(env):
    """One light pass from our best copy, then one-shot and patched rewrites of the held-out drafts."""
    from talklikeahuman.train.codec import cosine_lr

    steps, held, plan = load(finished())
    if plan != json.loads(PLAN.read_text()):
        raise ValueError("Plan drift")
    out = RUN / "train"
    with r1.free_run(env, out) as (codec, trainer, loop, _):
        trainer.load_state(native_train.saved(TRAIN["start"])[0]).result()
        loop.log("loaded", source=TRAIN["start"], plan=digest(plan))
        refs = references(loop, steps)

        def look(name):
            """Save the copy, so a dropped run can go on from here. Then ten answers, only to see whether the model checks itself yet. They are not judged and choose nothing."""
            (out / name).mkdir()
            write(loop.sampler(name), codec, loop, held[:10], "patched", patch.EFFORT, out / name)
            lists = [patch.parts(r["thinking"])[1] for r in read(out / name / "samples.jsonl")]
            loop.log("look", name=name, checks=sum(bool(x) for x in lists), says_clean=sum(x is not None and x.strip() == patch.CLEAN for x in lists), of=len(lists))
            if name == "patch-step16" and not any(lists):
                raise SystemExit("Stopped: no slip list in ten answers after 16 updates")

        teach(loop, steps, refs, [cosine_lr(n, len(steps), *TRAIN["lr"], max(1, round(0.05 * len(steps)))) for n in range(1, len(steps) + 1)], look)
        sampler = loop.sampler("patch1")
        write(sampler, codec, loop, held, "one-shot", "none", out)
        write(sampler, codec, loop, held, "patched", patch.EFFORT, out)


def answers(out):
    """Every finished text by a code the reader cannot decode. The hidden first try is read too, to see what the check adds. A cut-off answer has no text and counts as a miss."""
    drafts, texts, lost = {r["id"]: r["draft"] for r in read(r1.OUT / "drafts.jsonl")}, {}, Counter()
    for r in read(out / "samples.jsonl"):
        if r["status"].startswith("infra"):
            raise ValueError("A request failed on the server's side; write it again before judging")
        if r["status"] != "ok":
            lost[r["condition"]] += 1
            continue
        found = {ARMS.index(r["condition"]): r["text"]}
        if r["condition"] == "patched" and patch.parts(r["thinking"])[1]:
            found[2] = patch.parts(r["thinking"])[0]
        texts |= {f"{r['id']}~{slot}": dict(draft=drafts[r["id"]], rewrite=x) for slot, x in found.items()}
    return texts, lost


def judge(out, workers):
    """Two Astra readings of each text, a third where they disagree, two votes to pass. Then the texts are saved for EcoSlop."""
    texts, _ = answers(out)
    got = [reading(k, texts, workers) for k in (0, 1)]
    split = {c: texts[c] for c in texts if len({bool(g.get(c, {}).get("faithful")) for g in got}) == 2}
    got.append(reading(2, split, workers) if split else {})
    (out / "votes.json").write_text(json.dumps({c: [g.get(c) for g in got] for c in texts}))
    save(out / "signal-texts.jsonl", [dict(code=c, text=r["rewrite"]) for c, r in sorted(texts.items())])


def report(out):
    """The three frozen checks in benchmarks/native/patch.md, and the numbers behind them."""
    (texts, lost), votes = answers(out), json.loads((out / "votes.json").read_text())
    path = out / "signal-scores.jsonl"
    seen, line = ({r["code"]: r["pg41_logit"] for r in read(path)} if path.exists() else {}), r1.cut(29)
    for slot, name in enumerate(ARMS):
        mine = [c for c in texts if c.endswith(f"~{slot}")]
        good = [c for c in mine if sum(bool(v and v["faithful"]) for v in votes[c]) >= 2]
        row = dict(finished=len(mine), cut_off=lost[name], faithful=len(good), copied=round(sum(overlap(texts[c]["rewrite"], texts[c]["draft"]) for c in mine) / max(1, len(mine)), 3))
        if seen:
            row |= dict(above_cut=sum(seen[c] >= line for c in mine), both=sum(seen[c] >= line for c in good))
        print(name, row)
        if name == "patched" and seen:
            print("frozen checks", dict(finish=row["finished"] >= 57, faithful=row["faithful"] >= 24, human_signal=row["above_cut"] >= 20))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["pick", "fix", "prepare", "smoke", "train", "judge", "report"])
    p.add_argument("--workers", type=int, default=20)
    p.add_argument("--env-file", type=Path)
    p.add_argument("--out", type=Path, default=RUN / "train")
    args = p.parse_args()
    dict(pick=pick, fix=lambda: fix(args.workers), prepare=prepare, smoke=lambda: smoke(args.env_file), train=lambda: train(args.env_file), judge=lambda: judge(args.out, args.workers), report=lambda: report(args.out))[args.action]()
