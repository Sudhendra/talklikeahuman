"""Continue stage 1 on native-draft pairs, then rewrite the same fresh drafts with an earlier and the new model.

Free Fireworks session only. The frozen plans are benchmarks/native/train.json and, for --tight, benchmarks/native/tight.json.
"""

import argparse
import json
import random
from collections import Counter, deque
from datetime import datetime, timezone
from pathlib import Path

from hip import pilot, sample, tidy
from talklikeahuman.core import REWRITE, digest, read, save
from talklikeahuman.data import instruction
from talklikeahuman.eval import grams, original30
from talklikeahuman.train.codec import Codec, batches, cosine_lr

FILES = [Path("data/native/capped/pairs.jsonl"), *(Path(f"data/native/scale/b0{i}/pairs.jsonl") for i in range(4))]
ROWS = Path("data/native/train/sft.jsonl")
DRAFTS = Path("data/native/train/drafts.jsonl")
PLAN = Path("benchmarks/native/train.json")
TIGHT = Path("data/native/tight/full.jsonl")
STAGE1 = Path("runs/hip2/events.jsonl")
RUN = Path("runs/native-train")
TRAIN = dict(rank=64, alpha=64, batch=64, lr=[1e-4, 1e-5], epochs=3, seed=42, held_pieces=40)
# One output per draft from each model, same seeds. "before" is the untouched stage 1 model.
SAMPLE = dict(temperature=1.0, seeds=1, passes=1)


PASSES = TRAIN["epochs"]  # stop after this many, on the same learning-rate schedule
NAMES = ("before", "after")


def use_tight():
    """Same recipe on the tightened pairs, stopped after one pass, tested on new drafts against the earlier first-pass copy."""
    global ROWS, DRAFTS, PLAN, PASSES, NAMES
    ROWS, DRAFTS = Path("data/native/tight/sft.jsonl"), Path("data/native/test2/drafts.jsonl")
    PLAN, PASSES, NAMES = Path("benchmarks/native/tight.json"), 1, ("first", "tight")


def saved(name):
    """Path of a state saved by the finished three-pass run."""
    events = [json.loads(x) for x in (RUN / "events.jsonl").read_text().splitlines()]
    (path,) = [e["path"] for e in events if e["event"] == "state" and e["name"] == name]
    return path, [e["nll"] for e in events if e["event"] == "validation"]


def split(pairs, held, seed):
    """Hold out whole human pieces, so no piece is in both parts."""
    # Pair IDs are the piece ID plus the drafter, such as r3670-g and r3670-c.
    piece = [p["id"].rsplit("-", 1)[0] for p in pairs]
    out = set(random.Random(seed).sample(sorted(set(piece)), held))
    return [dict(p, split="validation" if i in out else "train") for p, i in zip(pairs, piece, strict=True)]


def prepare():
    drafts = read(DRAFTS)
    if len(drafts) != 40 or len({d["id"] for d in drafts}) != 40:
        raise ValueError("Expected 40 test drafts")
    tests = set().union(*(grams(d["draft"]) for d in original30() + pilot() + drafts))
    pairs, dropped = [], 0
    for path in FILES:
        for p in read(path):
            p = dict(p, ai=tidy(p["ai"]), human=tidy(p["human"]))
            if any(len(grams(p[k]) & tests) > 3 for k in ("ai", "human")):
                dropped += 1
            else:
                pairs.append(p)
    ROWS.parent.mkdir(parents=True, exist_ok=True)
    rows = split(pairs, TRAIN["held_pieces"], TRAIN["seed"])
    if PASSES == 1:  # the same pieces stay held out; only the AI side is replaced
        fixed = {r["id"]: tidy(r["ai"]) for r in read(TIGHT) if r["kept"]}
        rows = [dict(r, ai=fixed[r["id"]]) for r in rows if r["id"] in fixed]
    save(ROWS, rows)
    return dropped


def start():
    """The stage 1 final training state."""
    (path,) = [e["path"] for e in map(json.loads, STAGE1.read_text().splitlines()) if e["event"] == "state" and e["name"] == "final"]
    return path


def load():
    codec, rows = Codec(), read(ROWS)
    parts = {"train": [], "validation": []}
    for r in rows:
        parts[r["split"]].append(codec.encode(instruction(r["ai"]) + [dict(role="assistant", content=r["human"])]))

    def pack(k, seed):
        return list(batches(parts[k], TRAIN["batch"], lambda x: len(x.ids), seed))

    epochs = [pack("train", TRAIN["seed"] + e) for e in range(TRAIN["epochs"])]
    val = pack("validation", TRAIN["seed"])
    report = dict(
        rows=digest(rows),
        pairs={k: len(v) for k, v in parts.items()},
        drafters=dict(Counter(r["model"] for r in rows)),
        response_tokens=sum(x.response for x in parts["train"]),
        tokens=sum(len(x.ids) for x in parts["train"]),
        steps=[len(e) for e in epochs],
        **(dict(passes=PASSES) if PASSES != TRAIN["epochs"] else {}),
        start="stage 1 final, fresh optimizer",
        train=TRAIN,
        instruction=digest(REWRITE),
        drafts=digest(read(DRAFTS)),
        sample=SAMPLE,
    )
    return epochs, val, report


def train(token, out, checkpoint=None, jobs=None):
    """Train and sample, or with a checkpoint name only sample that saved state in a new free run.

    jobs is a list of (drafts, sampling settings) and replaces the usual single rewrite of the test drafts."""
    import fireworks.training.sdk as sdk
    import httpx

    from talklikeahuman.train.account import BASE, confirm_run, inspect_account
    from talklikeahuman.train.engine import Loop, session

    epochs, val, report = load()
    if report != json.loads(PLAN.read_text())["run"]:
        raise ValueError("Plan drift")
    out.mkdir(parents=True)
    codec, drafts = Codec(), read(DRAFTS)
    with session(
        sdk, token, inspect_account(token), datetime.now(timezone.utc).date(), rank=TRAIN["rank"], alpha=TRAIN["alpha"]
    ) as (service, trainer), httpx.Client(
        base_url="https://api.fireworks.ai/v1/",
        headers={"Authorization": "Bearer " + token},
        timeout=20,
        trust_env=False,
    ) as client:
        loop = Loop(trainer, sdk, out)
        loop.log("session", tier="free", model=BASE, run=trainer.run_id, plan=digest(report))

        def active():
            return confirm_run(client, service.training_session_name, trainer.run_id)

        active()

        def rewrite(name):
            """Save a checkpoint of this run and sample it while the run is active, which is free."""
            _, snapshot = loop.save(name)
            if not snapshot.startswith(f"{active()}/{trainer.run_id}/"):
                raise RuntimeError("Sampler snapshot outside this run")
            sampler = service.create_sampling_client(model_path=snapshot, training_client=trainer)
            if sampler.deployment_sampler.model != f"{service.training_session_name}/checkpoints/{snapshot}":
                raise RuntimeError("Unexpected sampler route")
            for rows, spec in jobs or [(drafts, SAMPLE)]:
                sample(sampler, sdk, codec, active, rows, dict(spec, name=name), out, loop.log)

        if checkpoint:
            path, losses = saved(checkpoint)
            trainer.load_state(path).result()
            loop.log("loaded", source=checkpoint)
            loss = loop.validation(val)
            loop.log("validation", name=checkpoint, **loss)
            if all(abs(loss["nll"] - x) > 0.02 for x in losses):
                raise RuntimeError("Loaded state does not match any recorded loss")
            return rewrite(checkpoint)

        if PASSES == 1:
            trainer.load_state(saved("epoch1")[0]).result()
            loop.log("loaded", source="epoch1")
            rewrite(NAMES[0])
        trainer.load_state(start()).result()
        loop.log("loaded", source="stage 1 final")
        loop.log("validation", step=0, **loop.validation(val))
        if PASSES > 1:
            rewrite(NAMES[0])

        total, step, pending = sum(map(len, epochs)), 0, deque()

        def drain(keep):
            while len(pending) > keep:
                n, rate, back, move = pending.popleft()
                back.result()
                move.result()
                loop.log("sft", step=n, lr=rate, at=datetime.now(timezone.utc).isoformat(timespec="seconds"))

        for number, epoch in enumerate(epochs[:PASSES], 1):
            for batch in epoch:
                step += 1
                rate = cosine_lr(step, total, *TRAIN["lr"], round(0.05 * total))
                back = trainer.forward_backward(loop.datums(batch), "cross_entropy")
                pending.append((step, rate, back, loop.submit_step(rate)))
                drain(8)
            drain(0)
            loop.log("validation", step=step, **loop.validation(val))
            if number < PASSES:
                loop.log("state", name=f"epoch{number}", path=trainer.save_state(f"epoch{number}").result().path)
        rewrite(NAMES[1])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=["prepare", "train"])
    p.add_argument("--execute-free", action="store_true")
    p.add_argument("--env-file", type=Path)
    p.add_argument("--out", type=Path)
    p.add_argument("--checkpoint", help="only sample this saved state of the finished run")
    p.add_argument("--tight", action="store_true", help="use the tightened pairs, one pass and the second set of drafts")
    args = p.parse_args()
    if args.tight:
        use_tight()
    if args.stage == "prepare":
        report = dict(overlap_with_tests=prepare(), run=load()[2])
        PLAN.write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps(report, indent=2))
        return
    if not args.execute_free or not args.out or args.out.exists():
        p.error("Training needs --execute-free and a fresh --out directory")
    from talklikeahuman.train.account import key

    train(key(args.env_file), args.out, args.checkpoint)


if __name__ == "__main__":
    main()
