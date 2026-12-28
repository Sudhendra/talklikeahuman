"""Exercise the paired comparison without any model calls."""

import runpy

import pytest

from talklikeahuman.core import read

compare = runpy.run_path("scripts/compare_generators.py")


def test_word_change():
    distance = compare["edit_fraction"]
    assert distance("Don't go.", "DON’T GO!") == 0
    assert distance("It may rain", "It will rain") == pytest.approx(1 / 3)
    assert distance("Here we go", "Here we go again") == 0.25


def test_masking_and_drift():
    outputs = read("reports/generators/outputs-0.jsonl")
    grades = read("reports/generators/grades-0.jsonl")
    key, prompt = compare["packet"](outputs, "codex", 0)
    assert len(key) == 25
    assert all(
        set(x["model"] for x in batch) == set(compare["MODELS"])
        for batch in key.values()
    )
    assert not any(name in prompt.lower() for name in compare["MODELS"])
    assert prompt != compare["packet"](outputs, "gemini", 0)[1]
    assert len(compare["measure"](outputs, grades)) == 75
    with pytest.raises(ValueError, match="content changed"):
        compare["measure"](outputs, grades[::-1])


def test_eligibility():
    records = read("reports/generators/outputs-0.jsonl")
    grades = read("reports/generators/grades-0.jsonl")
    rows = compare["measure"](records, grades)
    assert any(x["usable"] for x in rows)
    for row in rows:
        if row["usable"]:
            assert row["codex"] == row["gemini"] == "P"
            assert (
                0.70 <= row["ratio"] <= 1.3 and row["anchor"] and row["edited"] >= 0.1
            )


def test_duplicate_candidates(tmp_path):
    file = tmp_path / "replies.json"
    file.write_text('{"x":"ok","x":"no"}')
    with pytest.raises(ValueError, match="duplicate key"):
        compare["strict_json"](file)
