"""Train Inkling to judge meaning the way Astra does, in a free Fireworks run. Its score decides which rewrites we learn from.

prepare freezes the rows, train runs and scores, report applies the rule in benchmarks/native/meaning.md."""

import argparse
import json
import random
from collections import Counter, deque
from datetime import datetime, timezone
from pathlib import Path

import native_prefer as np_
from native_judge import SETS, points
from talklikeahuman.core import digest, read, save
from talklikeahuman.train.codec import Codec, batches, cosine_lr

ROWS, PLAN = Path("data/native/meaning/rows.jsonl"), Path("benchmarks/native/meaning.json")
TRAIN = dict(rank=64, alpha=64, batch=64, lr=[1e-4, 1e-5], epochs=2, seed=11, held=0.15, bad_per_good=2)
ASK = (
    "Compare a draft with a rewrite of it. The rewrite keeps the meaning only if a careful reader would find nothing clearly lost, "
    "added or changed: facts, who did what, amounts, dates, order, conditions, negation, certainty, stance, advice, quotations. "
    "Wording, tone, sentence order and layout may differ freely.\n\nDRAFT:\n{draft}\n\nREWRITE:\n{rewrite}\n\n"
    "Does the rewrite keep the meaning? Answer yes or no."
)


def pairs():
    """Astra's verdicts on our own versions, then three sets from other drafts that are only ever used as a test."""
    rows, held = [], set()
    for hard in (False, True):
        if hard:
            np_.use_hard()
        source = {d["id"]: d["draft"] for d in np_.drafts()}
        ids = sorted(source)
        held |= set(random.Random(TRAIN["seed"]).sample(ids, round(TRAIN["held"] * len(ids))))
        for r in read(np_.RUN / "judged.jsonl"):
            if np_.good(r) or np_.bad(r):
                rows.append(dict(id=r["code"], group=r["id"], set="dev" if r["id"] in held else "train", draft=source[r["id"]], rewrite=r["text"], keeps=np_.good(r)))
    for name, (folder, drafts) in SETS.items():
        source = {d["id"]: d["draft"] for d in read(drafts)}
        key, votes = (json.loads((folder / f).read_text()) for f in ("key.json", "judge.json"))
        rows += [dict(id=f"{name}-{c}", group=k["id"], set="test", draft=source[k["id"]], rewrite=k["text"], keeps=points(votes[c])[0] >= 2) for c, k in key.items()]
    saved = json.loads(Path("runs/rivals/prose.json").read_text())
    items = {r["id"]: r for r in json.loads(Path("data/prose-test.json").read_text())["items"]}
    for c, n in saved["codes"].items():
        arm, i = n.split("|")
        rows.append(dict(id=f"prose-{c}", group=i, set="test", draft=items[i]["draft"], rewrite=items[i]["replies"][arm]["text"], keeps=points(saved["readings"][c])[0] >= 2))
    return rows


def lesson(rows):
    """Every good rewrite, and twice as many bad ones, from the same drafts first."""
    good = [r for r in rows if r["set"] == "train" and r["keeps"]]
    near = {r["group"] for r in good}
    bad = [r for r in rows if r["set"] == "train" and not r["keeps"]]
    random.Random(TRAIN["seed"]).shuffle(bad)
    bad.sort(key=lambda r: r["group"] not in near)
    return good + bad[: TRAIN["bad_per_good"] * len(good)]


def load():
    codec, rows = Codec(), read(ROWS)

    def encode(r, answer):
        return codec.encode([dict(role="user", content=ASK.format(draft=r["draft"], rewrite=r["rewrite"])), dict(role="assistant", content=answer)])

    taught = [encode(r, "yes" if r["keeps"] else "no") for r in lesson(rows)]
    epochs = [list(batches(taught, TRAIN["batch"], lambda x: len(x.ids), TRAIN["seed"] + e)) for e in range(TRAIN["epochs"])]
    exam = [(r, encode(r, "yes")) for r in rows if r["set"] != "train"]
    exam = list(batches(exam, TRAIN["batch"], lambda x: len(x[1].ids), 0))
    report = dict(
        rows=digest(rows), train=TRAIN, ask=digest(ASK), steps=[len(e) for e in epochs], taught=len(taught),
        sets={k: dict(Counter("keeps" if r["keeps"] else "changed" for r in rows if r["set"] == k)) for k in ("train", "dev", "test")},
    )
    return epochs, exam, report


def auc(rows):
    a, b = ([r["score"] for r in rows if r["keeps"] is k] for k in (True, False))
    return round(sum((x > y) + 0.5 * (x == y) for x in a for y in b) / (len(a) * len(b)), 3)


def bar(rows, need=0.85):
    """The lowest score that still gives this share of right answers among those accepted. None if there is none."""
    best, right = None, 0
    for n, r in enumerate(sorted(rows, key=lambda r: -r["score"]), 1):
        right += r["keeps"]
        if right / n >= need and n >= 10:
            best = r["score"]
    return best


def at(rows, cut):
    got = [r for r in rows if cut is not None and r["score"] >= cut]
    right = sum(r["keeps"] for r in got)
    return dict(accepted=len(got), right=right, precision=round(right / max(1, len(got)), 3), found=round(right / max(1, sum(r["keeps"] for r in rows)), 3))


def report(out):
    """Checkpoint and bar come from the held-out drafts. The test sets are then scored once."""
    rows, all_rows = {r["id"]: r for r in read(ROWS)}, {}
    for f in sorted(out.glob("scores-*.json")):
        got = json.loads(f.read_text())
        all_rows[f.stem[7:]] = [dict(rows[i], score=s) for i, s in got.items()]
    dev = {n: [r for r in v if r["set"] == "dev"] for n, v in all_rows.items()}
    print({n: auc(v) for n, v in dev.items()})
    name = max((n for n in dev if n != "start"), key=lambda n: auc(dev[n]))
    cut = bar(dev[name])
    test = [r for r in all_rows[name] if r["set"] == "test"]
    result = dict(checkpoint=name, bar=cut, dev=at(dev[name], cut), test_auc=auc(test), test=at(test, cut))
    result["by_set"] = {s: at([r for r in test if r["id"].startswith(s + "-")], cut) for s in ("dev", "test", "prose")}
    result["passed"] = cut is not None and result["test"]["precision"] >= 0.85 and result["test"]["found"] >= 0.30
    print(json.dumps(result, indent=1))
    return result


def train(token, out):
    import fireworks.training.sdk as sdk

    from talklikeahuman.train.account import BASE, inspect_account
    from talklikeahuman.train.engine import Loop, scores, session

    epochs, exam, plan = load()
    if plan != json.loads(PLAN.read_text()):
        raise ValueError("Plan drift")
    out.mkdir(parents=True)
    with session(sdk, token, inspect_account(token), datetime.now(timezone.utc).date(), rank=TRAIN["rank"], alpha=TRAIN["alpha"]) as (service, trainer):
        loop = Loop(trainer, sdk, out)
        loop.log("session", tier="free", model=BASE, run=trainer.run_id, plan=digest(plan))

        def examine(name):
            sent = [(b, trainer.forward(loop.datums([x for _, x in b]), "cross_entropy")) for b in exam]
            got = {r["id"]: s for b, f in sent for (r, _), s in zip(b, scores(f.result(), [x for _, x in b]), strict=True)}
            (out / f"scores-{name}.json").write_text(json.dumps(got))
            loop.log("examined", name=name, count=len(got))

        examine("start")
        total, step, pending = sum(map(len, epochs)), 0, deque()

        def drain(keep):
            while len(pending) > keep:
                n, rate, back, move = pending.popleft()
                back.result()
                move.result()
                loop.log("sft", step=n, of=total, lr=rate, at=datetime.now(timezone.utc).isoformat(timespec="seconds"))

        for number, epoch in enumerate(epochs, 1):
            for batch in epoch:
                step += 1
                rate = cosine_lr(step, total, *TRAIN["lr"], max(1, round(0.05 * total)))
                back = trainer.forward_backward(loop.datums(batch), "cross_entropy")
                pending.append((step, rate, back, loop.submit_step(rate)))
                drain(8)
            drain(0)
            loop.log("state", name=f"judge{number}", path=trainer.save_state(f"judge{number}").result().path)
            examine(f"judge{number}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=["prepare", "train", "report"])
    p.add_argument("--env-file", type=Path)
    p.add_argument("--out", type=Path, default=Path("runs/meaning"))
    args = p.parse_args()
    if args.stage == "prepare":
        ROWS.parent.mkdir(parents=True, exist_ok=True)
        save(ROWS, pairs())
        PLAN.write_text(json.dumps(load()[2], indent=2) + "\n")
        print(PLAN.read_text())
    elif args.stage == "report":
        report(args.out)
    else:
        from talklikeahuman.train.account import key

        train(key(args.env_file), args.out)
