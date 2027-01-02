"""One pass over the human originals that the writer has not seen yet, from one or more saved copies. Rules: benchmarks/native/red.md

The pairs come from native_scale.py: a text that a person wrote, and an AI draft with the same points. The writer learns to turn the second into the first.
Each result gets the usual look at the 60 held-out drafts and the score on held-out human originals. Free Fireworks session only."""

import argparse
import json
import signal
from collections import deque
from pathlib import Path

import native_red as nr
import native_round as r1
from native_train import ROWS, tidy
from talklikeahuman.core import read
from talklikeahuman.data import instruction
from talklikeahuman.eval import grams, original30
from talklikeahuman.train.codec import batches, cosine_lr

RUN = Path("runs/base")
POOL = Path("data/native/scale")
SET = dict(batch=64, lr=[1e-4, 1e-5], seed=42)


def fresh():
    """Pairs that no copy has learned from, without any whose person's text or draft shares wording with a test or held-out draft."""
    old = {r["id"] for r in read(ROWS)}
    tests = set().union(*(grams(r["draft"]) for r in original30() + nr.drafts(True) + nr.drafts(False)))
    rows = [dict(p, ai=tidy(p["ai"]), human=tidy(p["human"])) for f in sorted(POOL.glob("b*/pairs.jsonl")) for p in read(f) if p["id"] not in old]
    return [r for r in rows if all(len(grams(r[k]) & tests) <= 3 for k in ("ai", "human"))], len(rows)


def teach(loop, codec, rows):
    parts = list(batches([codec.encode(instruction(r["ai"]) + [dict(role="assistant", content=r["human"])]) for r in rows], SET["batch"], lambda x: len(x.ids), SET["seed"]))
    sent = deque()
    for n, part in enumerate(parts, 1):
        rate = cosine_lr(n, len(parts), *SET["lr"], max(1, round(0.05 * len(parts))))
        sent.append((n, rate, loop.trainer.forward_backward(loop.datums(part), "cross_entropy"), loop.submit_step(rate)))
        while len(sent) > (4 if n < len(parts) else 0):
            k, r, back, step = sent.popleft()
            back.result()
            step.result()
            loop.log("sft", step=k, of=len(parts), lr=r)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("starts", nargs="+", help="name=events file:copy, such as voice=runs/native-train/events.jsonl:epoch1")
    p.add_argument("--workers", type=int, default=20)
    p.add_argument("--env-file", type=Path, default=Path("../infer-climb/env"))
    args = p.parse_args()
    signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(SystemExit(143)))
    rows, found = fresh()
    print("new pairs", found, "used", len(rows), "people's texts", len({r["id"].rsplit("-", 1)[0] for r in rows}), flush=True)
    out = RUN / f"run{len(list(RUN.glob('run*/')))}"
    with r1.free_run(args.env_file, out) as (codec, trainer, loop, _):
        loop.log("pairs", found=found, used=len(rows), settings=SET)
        raw = nr.sampler(loop, "raw")
        for n, start in enumerate(args.starts):
            name, at = start.split("=")
            file, copy = at.rsplit(":", 1)
            (path,) = [e["path"] for e in map(json.loads, Path(file).read_text().splitlines()) if e["event"] == "state" and e["name"] == copy]
            trainer.load_state(path).result()
            loop.log("loaded", name=name, source=at)
            teach(loop, codec, rows)
            nr.look(loop, codec, nr.sampler(loop, name), raw, n, args.workers, out)


if __name__ == "__main__":
    main()
