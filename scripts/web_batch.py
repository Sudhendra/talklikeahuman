"""Export one local batch of paired text files for the Pangram dashboard."""

import argparse
import csv
import json
from pathlib import Path

from talklikeahuman.core import digest, read, REWRITE
from talklikeahuman.train.plan import MANIFEST, ROOT, reserve
from talklikeahuman.train.pangram import BATCHES, REPORT, batch_ids, expanded_pairs


WEB = Path("runs/pangram")


def training_pool():
    files = json.loads(MANIFEST.read_text())["files"]
    plan = json.loads(Path("reports/preflight/inkling.json").read_text())

    def checked(name):
        items = read(ROOT / name)
        if digest(items) != files[name]["digest"] or digest(files) != plan["manifest"]:
            raise ValueError("Training data differs from preflight")
        return items

    meta = {x["family"]: x for x in checked("decisions.jsonl")}
    supervised = {x["family"]: x for x in checked("sft.jsonl")}
    excluded = reserve(supervised, meta)
    if excluded != set(plan["sft_dev"]):
        raise ValueError("Development split changed")
    pool = {
        fid: (meta[fid], record)
        for fid, record in supervised.items()
        if fid not in excluded
    }
    preference = {r["family"] for r in checked("reversal.dpo.jsonl")}
    dev = reserve(preference, meta)
    if dev != set(plan["preference_dev"]):
        raise ValueError("Preference development split changed")
    extra = expanded_pairs(meta, excluded | dev)
    for fid in pool.keys() & extra.keys():
        if pool[fid][1] != extra[fid][1]:
            raise ValueError("Original supervised pair changed")
    pool.update(extra)
    return pool


def selection(pool, name):
    first = {}
    for fid in sorted(pool, key=lambda x: digest(["web1", x])):
        if pool[fid][0]["role"] == "sft":
            first.setdefault(pool[fid][0]["domain"], fid)
    if name == "web-01":
        return [fid for _, fid in sorted(first.items())]
    previous = set(first.values())
    for current in BATCHES[1:]:
        ids = codex_ids(pool, previous, batch_ids(current))
        if current == name:
            return ids
        previous.update(ids)
    raise ValueError("Unknown batch")


def codex_ids(pool, previous, ids):
    if len(ids) != 50 or len(set(ids)) != 50 or previous.intersection(ids):
        raise ValueError("Need 50 distinct new training families")
    if any(
        fid not in pool or pool[fid][0]["selection"]["generator"] != "codex"
        for fid in ids
    ):
        raise ValueError("Outside Codex training pool")
    return ids


def batch(name="web-01", pool=None):
    if pool is None:
        pool = training_pool()
    rows = list(documents(pool, name))
    if name in BATCHES[2:]:
        manifest = json.loads((REPORT / "uploads.json").read_text())[name]
        if digest([[r["filename"], text] for r, text in rows]) != manifest["digest"]:
            raise ValueError(f"Frozen upload changed for {name}")
    return rows


def documents(pool, name):
    for fid in selection(pool, name):
        meta, record = pool[fid]
        domain = meta["domain"]
        draft, source = record["messages"]
        if not draft["content"].startswith(REWRITE + "\n\n"):
            raise ValueError("Unexpected prompt")
        for role, text in [
            ("draft", draft["content"].removeprefix(REWRITE + "\n\n")),
            ("original", source["content"]),
        ]:
            words = len(text.split())
            if words < 50:
                raise ValueError("Below dashboard minimum")
            yield (
                {
                    "filename": f"{fid}-{role}.txt",
                    "domain": domain,
                    "words": words,
                    "credits_est": (words + 99) // 100,
                    "source": meta["source_url"],
                    "author": meta["author"],
                    "license": meta["metadata"]["current_license"],
                    "generator": meta["selection"]["generator"]
                    if role == "draft"
                    else "",
                },
                text,
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", nargs="?", default="web-01", choices=BATCHES)
    name = parser.parse_args().name
    pairs = list(batch(name))
    if len({text for _, text in pairs}) != len(pairs):
        raise ValueError("Duplicate text")
    folder = WEB / name
    folder.mkdir(parents=True, exist_ok=False)
    with (folder.with_suffix(".csv")).open("x", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, fieldnames=list(pairs[0][0]))
        writer.writeheader()
        for row, text in pairs:
            (folder / row["filename"]).write_text(text, encoding="utf8")
            writer.writerow(row)
    print(
        len(pairs),
        "files,",
        sum(row["words"] for row, _ in pairs),
        "words,",
        sum(row["credits_est"] for row, _ in pairs),
        "estimated web credits",
    )
