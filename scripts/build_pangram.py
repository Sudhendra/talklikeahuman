"""Build a local SFT dataset from reviewed browser results, without network access."""

import csv
import json
from collections import Counter
from pathlib import Path

from talklikeahuman.core import digest, save
from talklikeahuman.train.pangram import BATCHES, REPORT
from web_batch import WEB, batch, selection, training_pool

OUT = Path("data/pangram")


def missing_reports(row):
    # Preserve the successful side of a failed upload. Never infer its partner.
    missing = set()
    for side in ("draft", "original"):
        fields = ["words", "human_pct"]
        if side == "draft":
            fields.extend(["dashboard", "assisted_pct", "ai_pct"])
        values = [row[f"{side}_{k}"] for k in fields]
        if all(v == "" for v in values):
            missing.add(side)
        elif any(v in ("", None) for v in values) or int(values[0]) < 50:
            raise ValueError(f"Incomplete or invalid {side} report")
    if bool(missing) != (row["review"] == "upload_failed"):
        raise ValueError("Missing report must match upload failure")
    return missing


def decision(row):
    missing = missing_reports(row)
    unassigned = int(row.get("draft_unassigned_pct") or 0)
    if unassigned not in (0, 1) or (unassigned and "draft" in missing):
        raise ValueError("Invalid unassigned share")
    if "original" not in missing and not 0 <= int(row["original_human_pct"]) <= 100:
        raise ValueError("Invalid original percentage")
    if "draft" not in missing:
        parts = [int(row[f"draft_{k}_pct"]) for k in ("human", "assisted", "ai")]
        if sum(parts) + unassigned != 100 or min(parts) < 0:
            raise ValueError("Invalid Pangram percentages")
        label = row["draft_dashboard"]
        if label not in {"Human", "Mixed", "AI"} or (label == "Human") != (
            parts[0] + unassigned == 100
        ):
            raise ValueError("Check dashboard label against breakdown")
    if missing:
        return "pending"
    if row["generator"] != "codex":
        return "other_generator"
    if int(row["original_human_pct"]) != 100 or row["draft_dashboard"] == "Human":
        return "no_contrast"
    if unassigned or row["review"] != "contrast":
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
