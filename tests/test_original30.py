"""Offline tests for the fixed AI-originated test set."""

import csv
import hashlib
import json
import shutil
from collections import Counter
from pathlib import Path

import pytest

from talklikeahuman.data import audit_overlap
from talklikeahuman.eval import original30, run

ROOT = Path("benchmarks/original30")


def test_original30_protocol(tmp_path):
    assert (
        hashlib.sha256((ROOT / "manifest.json").read_bytes()).hexdigest()
        == "52e19b6a259c32b946718aa86295e6e3becb4e96f6fa3bff05979b178088002f"
    )
    rows = original30()
    manifest = json.loads((ROOT / "manifest.json").read_text())
    with (ROOT / "briefs.tsv").open() as f:
        briefs = list(csv.DictReader(f, delimiter="\t"))
    assert len(rows) == len(briefs) == 30
    counts = Counter()
    for row, brief in zip(rows, briefs, strict=True):
        for key in ("id", "generator", "genre"):
            assert row[key] == brief[key]
        assert row["family"] == row["id"]
        assert row["model"] == manifest["models"][row["generator"]]
        assert len(row["draft"].split()) == manifest["words"][row["id"]]
        counts[row["genre"], row["generator"]] += 1
    assert len(counts) == 15 and set(counts.values()) == {2}
    assert len({g for g, _ in counts}) == 5
    assert {m for _, m in counts} == {"codex", "llama", "gemini"}
    audit_overlap({r["id"]: [r["draft"]] for r in rows})
    assert run(rows, tmp_path, provider="copy")["total"] == 30


@pytest.mark.parametrize("filename", ["briefs.tsv", "drafts.jsonl"])
def test_original30_detects_changes(tmp_path, filename):
    folder = tmp_path / "copy"
    shutil.copytree(ROOT, folder)
    with (folder / filename).open("ab") as f:
        f.write(b" ")
    with pytest.raises(ValueError, match="hash mismatch"):
        original30(folder)
