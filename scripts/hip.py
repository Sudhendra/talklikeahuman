"""Stage 1. Train Inkling on AI paraphrase -> human original, then sample rewrites in the free session."""

import argparse
import json
import random
import re
from collections import Counter, deque
from datetime import datetime, timezone
from pathlib import Path

from talklikeahuman.core import REWRITE, digest, read, save
from talklikeahuman.data import instruction
from talklikeahuman.eval import grams, original30
from talklikeahuman.train.codec import Codec, batches

SOURCE = Path("data/hip/train.parquet")
SHA = "9cd8df86bbf1299c6f12434ea9b711a46e95e4f2bb8e7e9b9ff3dd7a2fd10b99"
ROWS = Path("data/hip/sft.jsonl")
PLAN = Path("benchmarks/hip/plan.json")
PILOT = Path("runs/astra4/texts")
FILTER = dict(min_score=9, ratio=[0.8, 1.35], max_jaccard=0.16, new_numbers=0, new_names=1)
TRAIN = dict(rank=64, alpha=64, batch=64, lr=[2e-4, 1e-5], epochs=2, seed=42, validation=128)
# Free only inside the active session. Every condition is fixed before training.
SAMPLES = [
    dict(name="final-hot", at="final", temperature=1.0, seeds=8, passes=3, inputs="pilot"),
    dict(name="final-cool", at="final", temperature=0.45, seeds=8, passes=1, inputs="pilot"),
    dict(name="early-hot", at="early", temperature=1.0, seeds=8, passes=1, inputs="pilot"),
    dict(name="held-hot", at="final", temperature=1.0, seeds=1, passes=1, inputs="held"),
    dict(name="held-cool", at="final", temperature=0.45, seeds=1, passes=1, inputs="held"),
]
TOP_P, MAX_TOKENS, HELD = 0.95, 1024, 24


def words(text):
    return re.findall(r"[a-z0-9']+", text.lower().replace("’", "'"))


def jaccard(a, b):
    a, b = ({tuple(w[i : i + 4]) for i in range(len(w) - 3)} for w in (words(a), words(b)))
    return len(a & b) / max(1, len(a | b))


def names(text):
    """Capitalized words that do not open a sentence."""
    return {
        m[1].lower() for m in re.finditer(r"(?<=[a-z0-9,;:)] )([A-Z][A-Za-z]{2,})", text)
    }


def numbers(text):
    return set(re.findall(r"\d+", text))


def reject(row):
    human, ai = row["text"], row["paraphrased_text"]
    if row["gpt5_nano_semantic_score"] < FILTER["min_score"]:
        return "meaning score"
    lo, hi = FILTER["ratio"]
    if not lo <= len(human.split()) / len(ai.split()) <= hi:
        return "length"
    if "(CNN)" in human or re.search(r"[$\\{}<>|]|http|@|\[(?:citation|\d+)", human + ai):
        return "markup"
    if len(numbers(human) - numbers(ai)) > FILTER["new_numbers"]:
        return "number missing from input"
    if len(names(human) - set(words(ai))) > FILTER["new_names"]:
        return "names missing from input"
    if jaccard(human, ai) > FILTER["max_jaccard"]:
        return "copied phrasing"


def tidy(text):
    return re.sub(r"[ \t]+", " ", text.replace("\r", "")).strip()


def pilot():
    return [dict(id=f"a0{i}", draft=(PILOT / f"a0{i}-draft.txt").read_text().strip()) for i in range(1, 5)]


def prepare():
    import hashlib

    import pandas as pd

    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != SHA:
        raise ValueError("Dataset changed")
    raw = pd.read_parquet(SOURCE).to_dict("records")
    reasons, kept = Counter(), []
    tests = [r["draft"] for r in original30() + pilot()]
    held_grams = set().union(*(grams(t) for t in tests))
    for i, row in enumerate(raw):
        row = dict(row, text=tidy(row["text"]), paraphrased_text=tidy(row["paraphrased_text"]))
        why = reject(row)
        if not why and any(
            len(grams(row[k]) & held_grams) > 3 for k in ("text", "paraphrased_text")
        ):
            why = "overlap with evaluation"
        reasons[why or "kept"] += 1
        if not why:
            kept.append(dict(id=f"hip-{i}", source=row["source"], ai=row["paraphrased_text"], human=row["text"]))
    random.Random(TRAIN["seed"]).shuffle(kept)
    for i, row in enumerate(kept):
        row["split"] = "validation" if i < TRAIN["validation"] else "train"
    save(ROWS, kept)
    return kept, dict(reasons)


def load():
    codec = Codec()
    rows = read(ROWS)
    split = {"train": [], "validation": []}
    for row in rows:
        split[row["split"]].append(
            codec.encode(instruction(row["ai"]) + [dict(role="assistant", content=row["human"])])
        )

    def pack(k, seed):
        return list(batches(split[k], TRAIN["batch"], lambda x: len(x.ids), seed))

    epochs = [pack("train", TRAIN["seed"] + e) for e in range(TRAIN["epochs"])]
    sft, val = sum(epochs, []), pack("validation", TRAIN["seed"])
    report = dict(
        dataset="YixuanEvenXu/HIP-training-and-evaluation-data",
        sha256=SHA,
        rows=digest(rows),
        sources=dict(Counter(r["source"] for r in rows if r["split"] == "train")),
        pairs={k: len(v) for k, v in split.items()},
        response_tokens=sum(x.response for x in split["train"]),
        tokens=sum(len(x.ids) for x in split["train"]),
        steps=len(sft),
        early=len(epochs[0]),
        filter=FILTER,
        train=TRAIN,
        instruction=digest(REWRITE),
        pilot=digest(pilot()),
        samples=SAMPLES,
        decoding=dict(top_p=TOP_P, max_tokens=MAX_TOKENS),
    )
    return sft, val, report


def sample(sampler, sdk, codec, active, rows, spec, out, log):
    """Independent chains. Each later pass rewrites that chain's previous output."""
    from talklikeahuman.train.rollout import STOP, visible_text

    chains = [
        dict(id=r["id"], seed=1000 * j + i, text=r["draft"])
        for i, r in enumerate(rows)
        for j in range(spec["seeds"])
    ]
    for step in range(1, spec["passes"] + 1):
        pending, done = deque(), []

        def collect():
            chain, request = pending.popleft()
            try:
                (seq,) = request.result(timeout=600).sequences
                raw = codec.tok.decode(list(seq.tokens), skip_special_tokens=False)
                text = visible_text(raw)
                status = "truncated" if seq.stop_reason != "stop" else "ok" if text else "invalid"
            except Exception as exc:
                text, status = "", "infra:" + type(exc).__name__
            done.append(
                dict(condition=spec["name"], step=step, id=chain["id"], seed=chain["seed"], status=status, text=text)
            )
            if status == "ok":
                chain["text"] = text
            else:
                chain["dead"] = True

        for chain in [c for c in chains if not c.get("dead")]:
            _, ids = codec.render(instruction(chain["text"]), True)
            params = sdk.SamplingParams(
                max_tokens=MAX_TOKENS,
                temperature=spec["temperature"],
                top_p=TOP_P,
                seed=chain["seed"] + 100000 * step,
                stop=[STOP],
            )
            active()
            pending.append(
                (chain, sampler.sample(prompt=sdk.ModelInput.from_ints(ids), num_samples=1, sampling_params=params))
            )
            if len(pending) == spec.get("inflight", 16):
                collect()
        while pending:
            collect()
        with (out / "samples.jsonl").open("a") as f:
            for row in done:
                print(json.dumps(row, ensure_ascii=False), file=f)
        log("sampled", condition=spec["name"], step=step, status=dict(Counter(r["status"] for r in done)))


def train(token, out):
    import fireworks.training.sdk as sdk
    import httpx

    from talklikeahuman.train.account import BASE, confirm_run, inspect_account
    from talklikeahuman.train.codec import cosine_lr
    from talklikeahuman.train.engine import Loop, session

    sft, val, report = load()
    if report != json.loads(PLAN.read_text())["run"]:
        raise ValueError("Plan drift")
    out.mkdir(parents=True)
    (out / "plan.json").write_text(json.dumps(report, indent=2))
    codec = Codec()
    held = [dict(id=r["id"], draft=r["ai"]) for r in read(ROWS) if r["split"] == "validation"][:HELD]
    inputs = dict(pilot=pilot(), held=held)
    today = datetime.now(timezone.utc).date()
    with session(
        sdk, token, inspect_account(token), today, rank=TRAIN["rank"], alpha=TRAIN["alpha"]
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

        def evaluate(at):
            path, snapshot = loop.save(at)
            account = active()
            if not snapshot.startswith(f"{account}/{trainer.run_id}/"):
                raise RuntimeError("Sampler snapshot outside this run")
            sampler = service.create_sampling_client(model_path=snapshot, training_client=trainer)
            expected = f"{service.training_session_name}/checkpoints/{snapshot}"
            if sampler.deployment_sampler.model != expected:
                raise RuntimeError("Unexpected sampler route")
            for spec in SAMPLES:
                if spec["at"] == at:
                    sample(sampler, sdk, codec, active, inputs[spec["inputs"]], spec, out, loop.log)

        loop.log("validation", step=0, **loop.validation(val))
        total, pending = len(sft), deque()
        early = report["early"]
        hi, lo = TRAIN["lr"]

        def drain(keep):
            while len(pending) > keep:
                step, rate, tokens, back, move = pending.popleft()
                back.result()
                move.result()
                loop.log("sft", step=step, lr=rate, response_tokens=tokens)

        for step, batch in enumerate(sft, 1):
            rate = cosine_lr(step, total, hi, lo, round(0.05 * total))
            back = trainer.forward_backward(loop.datums(batch), "cross_entropy")
            pending.append((step, rate, sum(x.response for x in batch), back, loop.submit_step(rate)))
            drain(8)
            if step % 40 == 0 and step not in (early, total):
                drain(0)
                path = trainer.save_state(f"step{step}").result().path
                loop.log("state", name=f"step{step}", path=path)
            if step == early:
                drain(0)
                loop.log("validation", step=step, **loop.validation(val))
                evaluate("early")
        drain(0)
        loop.log("validation", step=total, **loop.validation(val))
        evaluate("final")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=["prepare", "train"])
    p.add_argument("--execute-free", action="store_true")
    p.add_argument("--env-file", type=Path)
    p.add_argument("--out", type=Path)
    args = p.parse_args()
    if args.stage == "prepare":
        kept, reasons = prepare()
        report = dict(filtering=reasons, run=load()[2])
        PLAN.write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps(report, indent=2))
        return
    if not args.execute_free or not args.out or args.out.exists():
        p.error("Training needs --execute-free and a fresh --out directory")
    from talklikeahuman.train.account import key

    train(key(args.env_file), args.out)


if __name__ == "__main__":
    main()
