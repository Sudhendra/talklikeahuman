from pathlib import Path
import sys
import pytest

sys.path.insert(0, str(Path("scripts").resolve()))
from fact_edits import mutate, validate_edit


def test_whole_term_exact_round_trip():
    texts = ["I waited 14 days.", "It took 14 days.", "I had to wait 14 days."]
    other = mutate(texts, ["time", "14 days", "21 days"])
    assert mutate(other, ["time", "21 days", "14 days"]) == texts
    assert all("21 days" in s for s in other)


@pytest.mark.parametrize(
    "text",
    [
        "It took 114 days.",
        "No time elapsed.",
        "14 days and 14 days",
        "14 days or 21 days",
        "14 days and 14 DAYS",
        "14 days or 21 DAYS",
        "14 dayslong",
    ],
)
def test_ambiguous_or_missing_span(text):
    with pytest.raises(ValueError):
        mutate(["I waited 14 days.", text], ["time", "14 days", "21 days"])


@pytest.mark.parametrize(
    "spec",
    [
        ["time", "week", "Week"],
        ["quantity", "2", "2"],
        ["unknown", "a", "b"],
        ["time", "week", " "],
        ["time", "week", "a\nb"],
    ],
)
def test_bad_edit(spec):
    with pytest.raises(ValueError):
        mutate(["week"], spec)


def test_review_format():
    validate_edit("edit", {"x": None, "y": ["time", "week", "month"]})
    validate_edit("verify", {"x": "F Changes meaning twice", "y": "P"})
    for data in ({"x": True}, {"x": "F"}, {"x": "Pass"}):
        with pytest.raises(ValueError):
            validate_edit("verify", data)
