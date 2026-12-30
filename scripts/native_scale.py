"""Build pairs in resumable batches until the target is reached. Stops by itself when calls fail or a batch goes bad."""

import argparse
import os
import random
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from talklikeahuman.core import read, save

sys.path.insert(0, str(Path(__file__).parent))
from native_pairs import spread, unused  # noqa: E402

POOL = Path("data/native")


def health(folder, pieces):
    """Return why this finished batch should stop the run, or None."""
    tasks = read(folder / "checked.jsonl")
    kept = sum(t["kept"] for t in tasks)
    if len(tasks) < 0.9 * 2 * pieces:
        return f"only {len(tasks)} of {2 * pieces} drafts came back"
    if sum(not t["first"] for t in tasks) > 0.1 * len(tasks):
        return "more than a tenth of the drafts were never checked"
    if kept < 0.5 * len(tasks):
        return f"only {kept} of {len(tasks)} were kept"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=POOL / "scale")
    p.add_argument("--have", type=int, required=True, help="pairs already built with the same recipe")
    p.add_argument("--target", type=int, default=2000)
    p.add_argument("--size", type=int, default=120, help="pieces per batch")
    args = p.parse_args()
    folders = sorted(args.out.glob("b*"))
    if not folders:
        rows = spread(unused(read(POOL / "labeled.jsonl"), POOL), 10**9)
        need = round((args.target - args.have) / 1.15)  # about 1.22 pairs kept per piece so far, less a margin
        rows = rows[:need]
        random.Random(1230).shuffle(rows)  # every batch gets the same mix of kinds
        for i in range(0, len(rows), args.size):
            save(args.out / f"b{i // args.size:02}" / "labeled.jsonl", rows[i : i + args.size])
        folders = sorted(args.out.glob("b*"))
    print("batches", len(folders), "pieces", sum(len(read(f / "labeled.jsonl")) for f in folders), flush=True)
    stop, total, guard = threading.Event(), [args.have], threading.Lock()

    def one(folder):
        pieces, began = len(read(folder / "labeled.jsonl")), time.time()
        for stage, made in (("points", "docs"), ("redo", "redone"), ("draft", "drafts"), ("check", "checked")):
            if stop.is_set():
                return
            done = folder / f"{made}.done"
            if done.exists():
                continue
            env = dict(os.environ, NATIVE_DATA=str(folder), NATIVE_WORKERS="7")
            with (folder / "log.txt").open("a") as log:
                code = subprocess.run([sys.executable, "scripts/native_pairs.py", stage, "--docs", "100000"], env=env, stdout=log, stderr=log).returncode
            if code:
                stop.set()
                print(f"STOPPED {folder.name}: {stage} failed, see {folder / 'log.txt'}", flush=True)
                return
            if stage == "draft" and len(read(folder / "drafts.jsonl")) < 0.9 * 2 * pieces:
                stop.set()
                print(f"STOPPED {folder.name}: too few drafts came back, a plan limit is likely", flush=True)
                return
            done.touch()
        why = health(folder, pieces)
        with guard:
            total[0] += sum(t["kept"] for t in read(folder / "checked.jsonl"))
            print(f"{folder.name} done in {(time.time() - began) / 60:.0f} min, pairs so far {total[0]}", flush=True)
            if why:
                print(f"STOPPED {folder.name}: {why}", flush=True)
            if why or total[0] >= args.target:
                stop.set()

    with ThreadPoolExecutor(2) as pool:
        list(pool.map(one, folders))
    print("finished" if total[0] >= args.target else "ended short", total[0], "of", args.target, flush=True)


if __name__ == "__main__":
    main()
