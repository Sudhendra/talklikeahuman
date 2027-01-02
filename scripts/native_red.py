"""Train the writer with a red pen: four tries per draft, Astra quotes the wrong words, code marks the copied ones, only those are blamed. Rules: benchmarks/native/red.md

trial does two small updates and throws the copy away. train runs until the last update and goes on from the last saved copy if it is started again.
check looks at saved copies.
Pangram and EcoSlop give no reward."""

import argparse
import json
import random
import signal
import time
from collections import Counter, defaultdict
from pathlib import Path

import native_round as r1
import native_train
from native_judge import JUDGE
from native_pairs import ask, chunks, overlap, run
from native_pairs import pack as packed
from native_tighten import guard
from talklikeahuman.core import read
from talklikeahuman.train import red

RUN = Path("runs/red5")  # earlier runs: runs/red, red2, red3 and red4. What each one taught us is in the rules
FROM = Path("runs/red3/run0/events.jsonl")  # this run goes on from one of its copies
BEST = Path("runs/red2/run0/events.jsonl")  # and is measured against its first look, which is our best copy
SET = dict(drafts=24, tries=4, updates=30, lr=3e-5, warm=3, seed=11, start="epoch1", go_on="w04", skip=51, window=32, most=1200, look=5, worse=0.5, voice=0.03)
POINT = JUDGE.rstrip().replace('"clear" or "slight"}]', '"clear" or "slight", "spot": S}]') + (
    "\nS is the shortest run of words that has to change for the claim to be right, copied from the rewrite character for character, so that it "
    "can be found by exact search. For something lost, S is the last three to six words of the rewrite before the place where it belongs. Never paraphrase in S.\n\n"
)
assert '"spot": S' in POINT


def shaped(v):
    return isinstance(v, dict) and isinstance(v.get("faithful"), bool) and isinstance(v.get("differences"), list) and all(
        isinstance(d, dict) and d.get("size") in ("clear", "slight") and isinstance(d.get("spot"), str) and isinstance(d.get("rewrite"), str) for d in v["differences"]
    )


def drafts(held):
    return [r for r in read(r1.OUT / "drafts.jsonl") if r["held"] is held]


def order():
    """Practice drafts in the order of use. The kinds take turns, and every draft is used once before any comes back."""
    out = []
    for turn in range(3):
        by, rng = defaultdict(list), random.Random(SET["seed"] + turn)
        for r in drafts(False):
            by[r["genre"]].append(r)
        for rows in by.values():
            rng.shuffle(rows)
        out += [rows[i] for i in range(max(map(len, by.values()))) for rows in by.values() if i < len(rows)]
    return out


def sampler(loop, name):
    """Saves the current copy and writes with it, 32 requests at a time instead of the library's 8."""
    import fireworks.training.sdk as sdk

    got = loop.sampler(name)
    got.deployment_sampler.concurrency_controller = sdk.AdaptiveConcurrencyController(initial_window=SET["window"], max_window=SET["window"] + 16)
    return got


def states():
    """Where this run starts, and the look at our best copy."""
    seen = lambda p: [json.loads(x) for x in p.read_text().splitlines()]
    (path,) = [e["path"] for e in seen(FROM) if e["event"] == "state" and e["name"] == SET["go_on"]]
    (first,) = [e for e in seen(BEST) if e["event"] == "look" and e["step"] == 0]
    return path, first


def anchor(loop, trainer, resume):
    """Opens the untrained model and the starting copy for reading probabilities, then loads the copy to go on from."""
    raw = sampler(loop, "raw")  # nothing is loaded yet
    trainer.load_state(native_train.saved(SET["start"])[0]).result()
    pen = sampler(loop, "ref")
    trainer.load_state(resume).result()
    return raw, pen


def likely(loop, pen, tries):
    """The log-probability that a copy gives to every token of these answers."""
    import fireworks.training.sdk as sdk

    loop.active()
    sent = {c: pen.compute_logprobs(sdk.ModelInput.from_ints(t["prompt"] + t["tokens"])) for c, t in tries.items()}
    out = {}
    for c, request in sent.items():
        try:
            got = request.result(timeout=900)
        except Exception as e:
            print("no probabilities for", c, type(e).__name__, flush=True)
            continue
        if len(got) != len(tries[c]["prompt"]) + len(tries[c]["tokens"]):
            raise RuntimeError(f"{len(got)} probabilities for {len(tries[c]['prompt'])} + {len(tries[c]['tokens'])} tokens")
        out[c] = got[len(tries[c]["prompt"]) :]
    if len(out) < 0.8 * len(tries):
        raise RuntimeError("Too few probabilities from the starting copy")
    return out


def worded(codec, t, values):
    """The values that belong to the visible text."""
    return [values[n] for n in places(codec, t["tokens"], t["text"])]


def write(loop, codec, pen, jobs):
    """jobs: (code, draft, seed). Returns the tokens, their log-probabilities and the text of each answer. A failed request is left out."""
    import fireworks.training.sdk as sdk
    from talklikeahuman.data import instruction
    from talklikeahuman.train.rollout import STOP, visible_text

    loop.active()
    sent, out, lost = [], {}, Counter()
    for code, draft, seed in jobs:
        ids = codec.render(instruction(draft), True)[1]
        params = sdk.SamplingParams(max_tokens=SET["most"], temperature=1.0, top_p=0.95, seed=seed, stop=[STOP])
        sent.append((code, draft, ids, pen.sample(prompt=sdk.ModelInput.from_ints(ids), num_samples=1, sampling_params=params)))
    for code, draft, ids, request in sent:
        try:
            (seq,) = request.result(timeout=900).sequences
        except Exception as e:
            lost[type(e).__name__] += 1
            continue
        tokens = list(seq.tokens)
        text = visible_text(codec.tok.decode(tokens, skip_special_tokens=False)) if seq.stop_reason == "stop" else ""
        out[code] = dict(draft=draft, prompt=ids, tokens=tokens, logprobs=list(seq.logprobs), text=text)
    if len(out) < 0.8 * len(jobs):
        raise RuntimeError(f"Too many failed requests: {dict(lost)}")
    return out, dict(lost)


def places(codec, tokens, text):
    """Where each token's characters are in the visible text."""
    ends = [len(codec.tok.decode(tokens[: n + 1], skip_special_tokens=False)) for n in range(len(tokens))]
    at = codec.tok.decode(tokens, skip_special_tokens=False).index(text)
    return {n: (max(a - at, 0), b - at) for n, (a, b) in enumerate(zip([0, *ends], ends)) if b > at and a < at + len(text) and b > a}


def read_all(stage, items, workers):
    """One Astra reading of every text, four to a request, never two of the same draft together."""
    codes = sorted(items, key=lambda c: (c.rsplit("~", 1)[1], c))
    got = {}
    for reply in run([lambda b=b: ask("codex", stage, packed(POINT, {c: dict(draft=items[c]["draft"], rewrite=items[c]["text"]) for c in b}), b, shaped) for b in chunks(codes, 4)], workers):
        got.update(reply or {})
    if len(got) < 0.7 * len(items):
        raise RuntimeError("Astra left too much unread")
    return got


def counted(texts, notes):
    """The numbers we watch, over the texts that were read."""
    rows = [(t["text"], t["draft"], sum(d["size"] == "clear" for d in notes[c]["differences"]), notes[c]["faithful"]) for c, t in texts.items() if c in notes]
    mean = lambda v: round(sum(v) / max(1, len(rows)), 3)
    pairs = lambda t: [*zip(w := [x for x, *_ in red.pieces(t.translate(red.PLAIN))], w[1:])]
    close = lambda t, d: len([p for p in pairs(t) if p in set(pairs(d))]) / max(1, len(pairs(t)))
    first = Counter(" ".join(t.lower().split()[:3]) for t, *_ in rows)
    return dict(read=len(rows), mistakes=mean([m for *_, m, _ in rows]), faithful=sum(f for *_, f in rows), near=sum(m <= 1 for *_, m, _ in rows), both=sum(f and overlap(t, d) <= 0.12 for t, d, _, f in rows), copied=mean([overlap(t, d) for t, d, *_ in rows]), two_word=mean([close(t, d) for t, d, *_ in rows]), length=mean([len(t.split()) / len(d.split()) for t, d, *_ in rows]), commas=mean([red.commas(t) for t, *_ in rows]), choppy=mean([red.choppy(t) for t, *_ in rows]), same_start=first.most_common(1)[0][1] if first else 0)


def lesson(codec, tries, notes, first, plain):
    """One item per try: its tokens with a reward for each. first holds the starting copy's log-probabilities and plain the untrained model's. Groups with fewer than two read tries teach nothing."""
    groups, out = defaultdict(list), []
    for c, t in tries.items():
        bad = red.broken(t["text"], t["draft"])
        if c in first and c in plain and (bad or c in notes):
            found = None if bad else red.costs(t["text"], t["draft"], notes[c]["differences"]) + red.dull(worded(codec, t, plain[c]))
            groups[c.rsplit("~", 1)[0]].append(dict(t, code=c, size=len(t["tokens"]), offsets={} if bad else places(codec, t["tokens"], t["text"]), pull=red.pulls(t["logprobs"], first[c]), found=found))
    for group in groups.values():
        if len(group) > 1:
            out += [dict(t, rewards=r) for t, r in zip(group, red.rewards(group), strict=True)]
    return out


def datum(sdk, t):
    import numpy as np

    ids, before, tensor = t["prompt"] + t["tokens"], len(t["prompt"]) - 1, sdk.TensorData.from_numpy
    row = lambda v: tensor(np.asarray([0.0] * before + list(v), dtype=np.float32))
    return sdk.Datum(model_input=sdk.ModelInput.from_ints(ids[:-1]), loss_fn_inputs=dict(target_tokens=tensor(np.asarray(ids[1:], dtype=np.int64)), logprobs=row(t["logprobs"]), advantages=row(t["rewards"])))


def packs(items, most=30000):
    out, size = [[]], 0
    for t in items:
        n = len(t["prompt"]) + len(t["tokens"])
        if out[-1] and size + n > most:
            out.append([])
            size = 0
        out[-1].append(t)
        size += n
    return out


def update(loop, items, rate):
    """One step on the whole batch. The reward code is the only thing that decides the direction."""
    sent = [loop.trainer.forward_backward([datum(loop.sdk, t) for t in part], "ppo", loss_fn_config=dict(clip_low_threshold=0.8, clip_high_threshold=1.2)) for part in packs(items)]
    step = loop.submit_step(rate)
    got = [f.result() for f in sent]
    step.result()
    return got


def drift(got, items):
    """How far the trainer's log-probabilities are from the writer's, over the answers' tokens."""
    import numpy as np

    gaps, rows = [], [o for g in got for o in g.loss_fn_outputs]
    for o, t in zip(rows, items, strict=True):
        if "logprobs" not in o:
            return None
        lp = o["logprobs"].to_numpy().reshape(-1)[len(t["prompt"]) - 1 :]
        gaps.append(np.abs(lp - np.asarray(t["logprobs"])))
    return round(float(np.concatenate(gaps).mean()), 4)


def one(loop, codec, pen, raw, ref, n, rows, rate, workers, folder):
    """Write, read, mark, learn."""
    clock, spent = time.time(), {}

    def lap(name):
        nonlocal clock
        spent[name], clock = round(time.time() - clock), time.time()

    jobs = [(f"{r['id']}~{k}", r["draft"], 1_000_000 + 1000 * n + 10 * i + k) for i, r in enumerate(rows) for k in range(SET["tries"])]
    tries, lost = write(loop, codec, pen, jobs)
    lap("write")
    fine = {c: t for c, t in tries.items() if not red.broken(t["text"], t["draft"])}
    notes = read_all("red", fine, workers)
    lap("read")
    first, plain = likely(loop, ref, tries), likely(loop, raw, tries)
    lap("compare")
    items = lesson(codec, tries, notes, first, plain)
    got = update(loop, items, rate)
    lap("learn")
    (folder / f"step{n:02}.json").write_text(json.dumps({c: dict(text=t["text"], note=notes.get(c)) for c, t in tries.items()}, ensure_ascii=False))
    seen = counted(fine, notes)
    gaps = [(a - b, "," in codec.tok.decode([x])) for c in first for a, b, x in zip(tries[c]["logprobs"], first[c], tries[c]["tokens"], strict=True)]
    away = dict(token=round(sum(g for g, _ in gaps) / len(gaps), 4), comma=round(sum(g for g, k in gaps if k) / max(1, sum(k for _, k in gaps)), 4))
    loop.log("update", step=n, lr=rate, learned=len(items), broken=len(tries) - len(fine), lost=lost, **seen, hard=freshness(codec, fine, plain), away=away, drift=drift(got, items), seconds=spent, window=pen.deployment_sampler.concurrency_controller.window_size)
    return items


def people(codec):
    """Held-out pairs of an AI draft and a person's text with the same points. How likely a copy finds these texts shows how much of people's voice it has kept."""
    from talklikeahuman.data import instruction
    from talklikeahuman.train.codec import batches

    rows = [r for r in read(native_train.ROWS) if r["split"] == "validation"]
    return list(batches([codec.encode(instruction(r["ai"]) + [dict(role="assistant", content=r["human"])]) for r in rows], 64, lambda x: len(x.ids)))


def freshness(codec, tries, plain):
    got = [red.hard(worded(codec, t, plain[c])) for c, t in tries.items() if c in plain]
    return round(sum(got) / max(1, len(got)), 3)


def look(loop, codec, pen, raw, n, workers, folder):
    """One answer for each of the 60 held-out drafts, read once. The same seeds every time."""
    rows = drafts(True)
    texts, lost = write(loop, codec, pen, [(f"{r['id']}~0", r["draft"], 100000 + i) for i, r in enumerate(rows)])
    fine = {c: t for c, t in texts.items() if not red.broken(t["text"], t["draft"])}
    notes = read_all("redlook", fine, workers)
    (folder / f"look{n:02}.json").write_text(json.dumps({c: dict(text=t["text"], note=notes.get(c)) for c, t in texts.items()}, ensure_ascii=False))
    voice = round(loop.validation(people(codec))["nll"], 4)  # our best copy has 0.977
    row = dict(step=n, finished=len(fine), lost=lost, voice=voice, hard=freshness(codec, fine, likely(loop, raw, fine)), **counted(fine, notes))
    loop.log("look", **row)
    return row


def stop(start, here, now):
    """The rules fixed before the run, against our best copy and against where this run began. None if it may go on."""
    if now["finished"] + sum(now["lost"].values()) < 57:
        return "fewer than 57 of 60 finished"
    if now["copied"] > start["copied"] + 0.01:
        return "copies more than at the start"
    if now["same_start"] > max(6, 2 * start["same_start"]):
        return "the same opening again and again"
    if now["mistakes"] >= start["mistakes"]:
        return "no fewer mistakes than our best copy"
    if now["step"] >= 10 and now["mistakes"] > here["mistakes"] + SET["worse"]:
        return "half a mistake more than where this run began"
    if now["step"] >= 10 and now["voice"] > here["voice"] + SET["voice"]:
        return "further from people's writing than where this run began"
    if now["step"] >= 10 and (now["commas"] > 6 or now["length"] > 1.15):
        return "too many commas or too long"


def events():
    return [json.loads(x) | dict(run=str(p.parent)) for p in sorted(RUN.glob("run*/events.jsonl")) for x in p.read_text().splitlines()]


def train(env, workers):
    """Goes on from the last saved copy. A copy is named after the number of updates it has seen."""
    seen = events()
    saved = {int(e["name"][1:]): e["path"] for e in seen if e["event"] == "state" and e["name"][0] == "w"}
    looks = {e["step"]: e for e in seen if e["event"] == "look"}
    if any(e["event"] == "stopped" for e in seen):
        raise SystemExit("This run was stopped by its rules")
    n, rows = max(saved, default=0), order()
    out = RUN / f"run{len(list(RUN.glob('run*')))}"
    go_on, first = states()
    with r1.free_run(env, out) as (codec, trainer, loop, _):
        raw, ref = anchor(loop, trainer, saved.get(n) or go_on)
        loop.log("loaded", step=n, settings=SET, rules=dict(pull=red.PULL, room=red.ROOM, pad=red.PAD, free=red.FREE, price=red.PRICE, line=red.LINE, dull=red.DULL))
        while True:
            pen = sampler(loop, f"w{n:02}")
            if n % SET["look"] == 0 and n not in looks:
                looks[n] = look(loop, codec, pen, raw, n, workers, out)
                why = n and stop(first, looks[0], looks[n])
                if why:
                    loop.log("stopped", step=n, why=why)
                    return
            if n >= SET["updates"]:
                loop.log("finished", step=n)
                return
            guard()
            n += 1
            at = (SET["skip"] + n - 1) * SET["drafts"]
            one(loop, codec, pen, raw, ref, n, rows[at : at + SET["drafts"]], SET["lr"] * min(1, n / SET["warm"]), workers, out)


def trial(env, workers):
    """Two updates on eight drafts at the full rate, and a check that the marked words became less likely and the texts still read."""
    out = RUN / f"trial{len(list(RUN.glob('trial*')))}"
    with r1.free_run(env, out) as (codec, trainer, loop, _):
        raw, ref = anchor(loop, trainer, states()[0])
        rows = order()[-16:]
        for n in (1, 2):
            pen = sampler(loop, f"t{n}")
            if n == 1:  # a copy must give its own answers the probabilities it wrote them with
                mine, _ = write(loop, codec, pen, [(f"{r['id']}~0", r["draft"], 7 + i) for i, r in enumerate(rows[:4])])
                back = likely(loop, pen, mine)
                gaps = [abs(a - b) for c in back for a, b in zip(mine[c]["logprobs"], back[c], strict=True)]
                loop.log("same", tokens=len(gaps), gap=round(sum(gaps) / len(gaps), 4))
            items = one(loop, codec, pen, raw, ref, n, rows[8 * n - 8 : 8 * n], SET["lr"], workers, out)
            after = [x for part in packs(items) for x in trainer.forward([datum(loop.sdk, t) for t in part], "ppo").result().loss_fn_outputs]
            moved = dict(blamed=[], credited=[], commas=[])
            for o, t in zip(after, items, strict=True):
                lp = o["logprobs"].to_numpy().reshape(-1)[len(t["prompt"]) - 1 :]
                for a, b, r, x in zip(lp, t["logprobs"], t["rewards"], t["tokens"], strict=True):
                    moved["blamed" if r < 0 else "credited"].append(float(a) - b)
                    if "," in codec.tok.decode([x]):
                        moved["commas"].append(float(a) - b)
            loop.log("moved", step=n, **{k: [len(v), round(sum(v) / max(1, len(v)), 4)] for k, v in moved.items()})


def check(env, workers, names):
    """The usual look at saved copies of this run that did not get one. No training."""
    out = RUN / f"check{len(list(RUN.glob('check*/')))}"
    saved = {e["name"]: e["path"] for e in events() if e["event"] == "state"}
    with r1.free_run(env, out) as (codec, trainer, loop, _):
        raw = sampler(loop, "raw")
        for name in names:
            guard()
            trainer.load_state(saved[name]).result()
            look(loop, codec, sampler(loop, f"c{name}"), raw, int(name[1:]), workers, out)


def pack(path, count=36, seed=36):
    """First tries for the owner to scan: one per held-out draft, drawn at random from those with at most one clear mistake, under neutral codes."""
    from race import cost

    folder = Path(path).parent / "upload"
    if folder.exists():
        raise SystemExit(f"{folder} exists; not overwriting")
    texts = json.loads(Path(path).read_text())
    good = sorted(c for c, t in texts.items() if t["note"] and sum(d["size"] == "clear" for d in t["note"]["differences"]) <= 1)
    key = {f"m{n:02}": dict(code=c, source=str(path), text=texts[c]["text"]) for n, c in enumerate(random.Random(seed).sample(good, count), 1)}
    folder.mkdir()
    for c, r in key.items():
        (folder / f"{c}.txt").write_text(r["text"])
    (folder.parent / "key.json").write_text(json.dumps(key, indent=1))
    print("to draw from", len(good), "files", len(key), "estimated credits", sum(cost(r["text"]) for r in key.values()))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["trial", "train", "check", "pack"])
    p.add_argument("names", nargs="*", help="check: the saved copies, like w03. pack: the file of a look")
    p.add_argument("--workers", type=int, default=20)
    p.add_argument("--env-file", type=Path, default=Path("../infer-climb/env"))
    args = p.parse_args()
    signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(SystemExit(143)))  # a stopped run still closes its session
    if args.action == "check":
        check(args.env_file, args.workers, args.names)
    elif args.action == "pack":
        pack(*args.names)
    else:
        dict(trial=trial, train=train)[args.action](args.env_file, args.workers)
