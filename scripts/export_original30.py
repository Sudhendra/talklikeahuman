"""Validate a completed local run and prepare separate TXT documents for manual checks."""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

from talklikeahuman.core import REWRITE, digest, read, save
from talklikeahuman.eval import check, original30


def prepare(rows, predictions, config):
    if config["inputs"] != digest(rows) or config["instruction"] != REWRITE:
        raise ValueError("Wrong test inputs or instruction")
    files = {}
    audits = []
    for offset, (src, pred) in enumerate(zip(rows, predictions, strict=True)):
        key, draft = src["id"], src["draft"]
        if (
            key != pred["id"]
            or pred["draft_hash"] != digest(draft)
            or pred["config"] != digest(config)
            or pred["seed"] != config["first_seed"] + offset
        ):
            raise ValueError(f"Prediction does not match {key}")
        text, status = pred["text"], pred["status"]
        details = check(draft, text)
        if status == "ok" and len(text.split()) < 50:
            status = "too_short"
        files[f"{key}-draft.txt"] = draft
        if status == "ok":
            files[f"{key}-inkling.txt"] = text
        audits.append(dict(id=key, status=status, **details))
    return files, audits


def write_documents(files, run):
    """Keep all paired files and provide a credit-saving, byte-exact scan set."""
    target = run / "pangram"
    unique = run / "pangram-unique"
    if target.exists() or unique.exists():
        raise FileExistsError("Existing scan folder")
    target.mkdir()
    unique.mkdir()
    seen = {}
    index = []
    for name, text in sorted(files.items()):
        (target / name).write_bytes(text.encode())
        scan = seen.setdefault(text, name)
        if scan == name:
            (unique / name).write_bytes(text.encode())
        words = len(text.split())
        index.append([name, words, (words + 99) // 100, digest(text), scan])
    with (run / "pangram.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            ["filename", "words", "estimated_credits", "text_digest", "scan_filename"]
        )
        writer.writerows(index)
    return index


def export(run):
    rows = original30()
    config = json.loads((run / "generation.json").read_text())
    preds = read(run / "predictions.jsonl")
    events = read(run / "events.jsonl")
    if [
        e["path"] for e in events if e["event"] == "snapshot" and e["name"] == "sft"
    ] != [config["model"]]:
        raise ValueError("Wrong sampler checkpoint")
    files, audits = prepare(rows, preds, config)
    index = write_documents(files, run)
    unique = [row for row in index if row[0] == row[4]]
    save(run / "audits.jsonl", audits)
    summary = dict(
        attempts=len(rows),
        status=dict(Counter(a["status"] for a in audits)),
        files=len(files),
        unique_files=len(unique),
        unique_estimated_credits=sum(row[2] for row in unique),
        estimated_credits=sum(row[2] for row in index),
        flags=dict(Counter(k for a in audits for k in a["flags"])),
        inputs=digest(rows),
        predictions=digest(preds),
    )
    (run / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    print(export(parser.parse_args().run))
