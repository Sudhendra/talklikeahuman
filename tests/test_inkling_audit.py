"""Public checks for the first run's descriptive statistics."""

import csv
import json
from pathlib import Path
from statistics import median


def test_overlap_counts_repeated_output_positions(monkeypatch):
    monkeypatch.syspath_prepend("scripts")
    from audit_inkling import describe

    result = describe([("One two three", "one two three one two three")])
    assert result["median_output_trigram_fraction_in_input"] == 0.5
    assert result["median_matching_prefix_words"] == 3
    assert result["median_word_edit"] == 0.5


def test_published_audit(monkeypatch):
    monkeypatch.syspath_prepend("scripts")
    from audit_inkling import training_labels

    folder = Path("reports/original30")
    result = json.loads((folder / "audit.json").read_text())
    ids = json.loads(Path("reports/pangram/training.json").read_text())["train_ids"]
    assert len(set(ids)) == result["train_targets"]["n"]
    assert training_labels(set(ids)) == result["train_labels"]
    with (folder / "edits.csv").open() as f:
        rows = list(csv.DictReader(f))
    for name, group in (
        ("test_outputs", rows),
        ("changed_test_outputs", [r for r in rows if r["identical"] == "0"]),
    ):
        vals = [float(r["edit_fraction"]) for r in group]
        assert len(vals) == result[name]["n"]
        assert abs(median(vals) - result[name]["median_word_edit"]) < 1e-5
        assert sum(v < 0.05 for v in vals) == result[name]["edits_under_5pct"]
