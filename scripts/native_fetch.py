"""Read random 1,000-page slices of dated FineWeb crawls and keep only clean prose pages. Needs pyarrow, fsspec and aiohttp."""

import argparse
import json
import random
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import fsspec
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).parent))
from native_pairs import clean  # noqa: E402

HUB = "https://huggingface.co"
REPO = "datasets/HuggingFaceFW/fineweb"
COLUMNS = ["text", "id", "url", "date", "language_score"]


def listing(folder):
    with urllib.request.urlopen(f"{HUB}/api/{REPO}/tree/main/{folder}?limit=1000", timeout=30) as r:
        return [x["path"] for x in json.load(r)]


def take(path, slices, seed):
    """Return the clean pages from a few random row groups of one file, and how many pages were read."""
    try:
        with fsspec.open(f"{HUB}/{REPO}/resolve/main/{path}", block_size=2**20).open() as raw:
            f = pq.ParquetFile(raw)
            picks = random.Random(seed).sample(range(f.metadata.num_row_groups), slices)
            rows = [r for g in picks for r in f.read_row_group(g, columns=COLUMNS).to_pylist()]
    except Exception as e:  # reported by the caller, never hidden
        return path, repr(e)[:120], 0
    return path, [r for r in rows if r["language_score"] >= 0.94 and str(r["date"])[:4] <= "2021" and clean(r["text"])], len(rows)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", required=True)
    p.add_argument("--files", type=int, default=24)
    p.add_argument("--slices", type=int, default=4)
    p.add_argument("--seed", type=int, required=True)
    args = p.parse_args()
    rng = random.Random(args.seed)
    crawls = sorted(c for c in listing("data") if "2014" <= c.split("CC-MAIN-")[-1][:4] <= "2021")
    picks = [rng.choice(crawls) for _ in range(args.files)]
    with ThreadPoolExecutor(8) as pool:
        files = dict(zip(sorted(set(picks)), pool.map(listing, sorted(set(picks)))))
        jobs = sorted({rng.choice([f for f in files[c] if f.endswith(".parquet")]) for c in picks})
        got = list(pool.map(lambda j: take(j, args.slices, f"{args.seed}{j}"), jobs))
    bad = [(j, r) for j, r, _ in got if isinstance(r, str)]
    rows = [dict(r, date=str(r["date"])) for _, part, _ in got if not isinstance(part, str) for r in part]
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(rows))
    print(f"files {len(jobs)}, failed {len(bad)} {bad[:2]}, pages read {sum(n for *_, n in got)}, clean pages {len(rows)}")


if __name__ == "__main__":
    main()
