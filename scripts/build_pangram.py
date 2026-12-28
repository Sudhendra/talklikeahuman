"""Build a local SFT dataset from reviewed browser results, without network access."""

import csv
import json
from collections import Counter
from pathlib import Path

from talklikeahuman.core import digest, save
from talklikeahuman.train.pangram import BATCHES, REPORT
from web_batch import WEB, batch, selection, training_pool

OUT = Path("data/pangram")


def decision(row):
    # The dashboard groups assisted and generated passages under Mixed.
    parts = [int(row[f"draft_{k}_pct"]) for k in ("human", "assisted", "ai")]
    target = int(row["original_human_pct"])
    if sum(parts) != 100 or not all(0 <= x <= 100 for x in [target, *parts]):
        raise ValueError("Invalid Pangram percentages")
    if min(int(row[k + "_words"]) for k in ("draft", "original")) < 50:
        raise ValueError("Invalid scanned word count")
    label = row["draft_dashboard"]
    if label not in {"Human", "Mixed", "AI"} or (label == "Human") != (parts[0] == 100):
        raise ValueError("Check dashboard label against breakdown")
    if row["generator"] != "codex":
        return "other_generator"
    if target != 100 or parts[0] == 100:
        return "no_contrast"
    if row["review"] != "contrast":
        return "review_hold"
    return "train"


def results(path, ids, pool):
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    found = {r["family"]: r for r in rows}
    if len(found) != len(rows) or set(found) != set(ids):
        raise ValueError(f"Duplicate, missing or unexpected family in {path}")
    for fid, row in found.items():
        meta = pool[fid][0]
        if (
            row["domain"] != meta["domain"]
            or row["generator"] != meta["selection"]["generator"]
        ):
            raise ValueError(f"Result metadata mismatch for {fid}")
    return found


def build():
    pool = training_pool()
    train, pending, ledger = [], [], []
    for name in BATCHES:
        ids = selection(pool, name)
        for info, text in batch(name, pool):
            if (WEB / name / info["filename"]).read_bytes() != text.encode():
                raise ValueError(f"Upload text changed for {info['filename']}")
        path = REPORT / f"{name}.csv"
        scores = results(path, ids, pool) if path.exists() else {}
        for fid in ids:
            meta, example = pool[fid]
            score = scores.get(fid)
            status = decision(score) if score else "pending"
            if status == "train":
                train.append(example)
            elif status == "pending":
                pending.append(example)
            ledger.append(
                dict(
                    family=fid,
                    batch=name,
                    preview_role=meta["role"],
                    status=status,
                    scores=score,
                    example_digest=digest(example),
                    generator=meta["selection"]["generator"],
                    author=meta["author"],
                    source=meta["source_url"],
                    domain=meta["domain"],
                    license=meta["metadata"]["current_license"],
                )
            )
    if len({r["family"] for r in ledger}) != len(ledger) or not train:
        raise ValueError("Overlapping batches or no confirmed examples")
    report = dict(
        counts=dict(Counter(x["status"] for x in ledger)),
        train_ids=[x["family"] for x in train],
        train_digest=digest(train),
        pending_digest=digest(pending),
        ledger_digest=digest(ledger),
    )
    save(OUT / "sft.jsonl", train)
    save(OUT / "pending.jsonl", pending)
    save(OUT / "provenance.jsonl", ledger)
    (REPORT / "training.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report["counts"])


if __name__ == "__main__":
    build()
