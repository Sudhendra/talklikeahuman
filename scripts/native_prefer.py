"""Build same-draft choices for preference training: several versions per draft, judged for meaning by Astra, then scanned by the owner."""

import argparse
import json
import math
import random
from collections import Counter, defaultdict
from pathlib import Path

from native_judge import JUDGE, shaped
from native_pairs import ask, chunks, overlap, pack, run
from native_tighten import guard
from talklikeahuman.core import digest, read, save

RUN = Path("runs/native-prefer")
MORE = Path("runs/native-prefer-more")  # the same job list, resumed with more requests open at once
VERSIONS, SCANS, CREDITS, COPY, SEED = 6, 200, 640, 0.25, 20261231


def drafts():
    """AI sides of the tightened training pairs. Held-out pieces and every test draft stay out."""
    return [dict(id=r["id"], draft=r["ai"], kind=r["kind"], model=r["model"]) for r in read(Path("data/native/tight/sft.jsonl")) if r["split"] == "train"]


def write(env):
    """Six versions of every draft from the first-pass copy, in free runs. Saved every 20 drafts; finished parts are not repeated."""
    from native_train import train
    from talklikeahuman.train.account import key

    done = {r["id"] for r in read(RUN / "samples.jsonl")} if RUN.exists() else set()
    jobs = [(part, dict(temperature=1.0, seeds=VERSIONS, passes=1, inflight=48)) for part in chunks(drafts(), 20) if part[0]["id"] not in done]
    train(key(env), MORE if done else RUN, "epoch1", jobs)


def versions():
    rows = [r for f in (RUN, MORE) for r in read(f / "samples.jsonl") if r["status"] == "ok"]
    return {f"{r['id']}~{r['seed'] // 1000}": r for r in rows}


def reading(k, items, workers):
    """One reading by Astra of each version, four different drafts to a request, in slices so the plan limit is checked."""
    order, batches = random.Random(k).sample(sorted(items), len(items)), []
    by_slot = defaultdict(list)
    for c in order:
        by_slot[c.rsplit("~", 1)[1]].append(c)
    batches = [b for codes in by_slot.values() for b in chunks(codes, 4)]
    got = {}
    for part in chunks(batches, 120):
        guard()
        replies = run([lambda b=b: ask("codex", f"prefer{k}", pack(JUDGE, {c: items[c] for c in b}), b, shaped) for b in part], workers)
        if sum(r is None for r in replies) > 0.25 * len(replies) + 1:
            raise SystemExit("Stopped: judge calls are failing")
        for r in replies:
            got.update(r or {})
        print(f"reading {k}: {len(got)} of {len(items)}", flush=True)
    return got


def judge(workers):
    """Every version is read once. Versions that pass are read again, and a good example must pass both."""
    source, rows = {d["id"]: d["draft"] for d in drafts()}, versions()
    items = {c: dict(draft=source[r["id"]], rewrite=r["text"]) for c, r in rows.items()}
    first = reading(0, items, workers)
    again = reading(1, {c: items[c] for c, v in first.items() if v["faithful"]}, workers)
    save(RUN / "judged.jsonl", [dict(code=c, id=r["id"], text=r["text"], readings=[first.get(c), again.get(c)]) for c, r in rows.items()])
    guard()


def good(row):
    return all(v and v["faithful"] for v in row["readings"])


def bad(row):
    """The first reading found a clear change."""
    v = row["readings"][0]
    return bool(v) and not v["faithful"] and any(d["size"] == "clear" for d in v["differences"])


def cost(text):
    return math.ceil(len(text.split()) * 1.02 / 100)


def choose(rows, source, scans=SCANS, credits=CREDITS, seed=SEED):
    """One good version for each draft that also has a bad one: the one sharing least wording with the draft."""
    by_draft = defaultdict(list)
    for r in rows:
        by_draft[r["id"]].append(r)
    picks = []
    for i, group in sorted(by_draft.items()):
        fine = [(overlap(r["text"], source[i]), r["code"], r) for r in group if good(r)]
        fine = [x for x in fine if x[0] <= COPY]
        if fine and any(map(bad, group)):
            picks.append(min(fine, key=lambda x: x[:2])[2])
    random.Random(seed).shuffle(picks)
    out, spent = [], 0
    for r in picks:
        if len(out) < scans and spent + cost(r["text"]) <= credits:
            out.append(r)
            spent += cost(r["text"])
    return out, spent, len(picks)


def upload():
    folder = RUN / "upload"
    if folder.exists():
        raise SystemExit(f"{folder} exists; not overwriting")
    info, rows = {d["id"]: d for d in drafts()}, read(RUN / "judged.jsonl")
    got, spent, available = choose(rows, {i: d["draft"] for i, d in info.items()})
    folder.mkdir()
    key = {f"w{n:03}": r["code"] for n, r in enumerate(got, 1)}
    for r, c in zip(got, key, strict=True):
        (folder / f"{c}.txt").write_text(r["text"])
    (RUN / "key.json").write_text(json.dumps(key, indent=1))
    n = Counter("good" if good(r) else "bad" if bad(r) else "unclear" for r in rows)
    print(f"versions {len(rows)} {dict(n)}; drafts with a good one {len({r['id'] for r in rows if good(r)})}, usable {available}")
    print(f"files {len(got)}, estimated credits {spent}, distinct texts {len({digest(r['text']) for r in got})}")
    print(Counter(info[r["id"]]["kind"] for r in got), Counter(info[r["id"]]["model"] for r in got))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["write", "judge", "upload"])
    p.add_argument("--env-file", type=Path)
    p.add_argument("--workers", type=int, default=20)
    args = p.parse_args()
    dict(write=lambda: write(args.env_file), judge=lambda: judge(args.workers), upload=upload)[args.action]()
