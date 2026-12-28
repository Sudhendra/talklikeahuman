from pathlib import Path
import sys
import pytest

sys.path.insert(0, str(Path("scripts").resolve()))
from build_training import orient, route, triplet, stratified
from talklikeahuman.data import validate
from talklikeahuman.core import digest
import random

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


def demo():
    return dict(
        id="demo",
        reference="I own 12 books.",
        distinct=True,
        provenance=dict(
            current_license="CC BY-SA",
            account=42,
            profile_matches=True,
            created="2016",
            edited=None,
        ),
        candidates={
            "codex": dict(text="I am the owner of 12 books.", eligible=True),
            "gemini": dict(text="12 books are mine.", eligible=True),
        },
    )


@pytest.mark.parametrize(
    "reverse,swap", [(False, False), (True, False), (False, True), (True, True)]
)
def test_both_directions(reverse, swap):
    row = demo()
    control, reversal = orient(row, ["quantity", "12", "15"], reverse, swap)
    validate([], control, reversal)
    assert control[0] == reversal[0]
    assert control[0]["prompt"][0]["content"].endswith(
        triplet(row)[1 + swap].replace("12", "15" if reverse else "12")
    )
    assert control[1]["chosen"] == reversal[1]["rejected"]
    for sample in control + reversal:
        prompt = sample["prompt"][0]["content"]
        assert (
            ("12" in prompt)
            == ("12" in sample["chosen"])
            != ("12" in sample["rejected"])
        )
    assert control[1]["prompt"][0]["content"].replace("15", "12") == reversal[1][
        "prompt"
    ][0]["content"].replace("15", "12")


def test_selection_gate():
    row = demo()
    p = {"stage": "accepted", "triplet_hash": digest(triplet(row))}
    assert route(row, p) == "fact"
    assert route(row, {**p, "stage": "verification failed"}) == "verification failed"
    row["candidates"]["codex"]["eligible"] = False
    assert route(row, p) == "sft"
    row["reference"] = "new text"
    with pytest.raises(ValueError, match="draft drift"):
        route(row, p)
    row["provenance"]["account"] = None
    assert route(row, p) == "provenance"


def test_stratification():
    data = [dict(id=i, domain=i % 5, words=220) for i in range(100)]
    result = stratified(data, 10, random.Random(50))
    assert result == stratified(data, 10, random.Random(50))
    assert len(set(x["id"] for x in result)) == 10
    assert all(sum(x["domain"] == d for x in result) == 2 for d in range(5))


def test_preview_round_trip(tmp_path, monkeypatch):
    import json
    import build_training as builder
    import view_training as viewer

    rows = []
    edits = {}
    for i in range(5):
        row = demo()
        sid = f"demo-{i}"
        row.update(
            id=sid,
            domain="travel",
            words=230,
            source_hash=digest(sid),
            author="a </script> test",
            answer_url="https://example.org/",
            author_profile="profile",
        )
        for m, c in row["candidates"].items():
            c["votes"] = {"codex": "P", "gemini": "P"}
            c["text"] += f" Example {i}."
            if i >= 2 and m == "gemini":
                c.update(
                    eligible=False, votes={"codex": "F missing detail", "gemini": "P"}
                )
        row["reference"] += f" Example {i}."
        if i < 2:
            edits[sid] = dict(
                stage="accepted",
                edit=["quantity", "12", "15"],
                triplet_hash=digest(triplet(row)),
            )
        rows.append(row)
    for module in [builder, viewer]:
        monkeypatch.setattr(module, "OUT", tmp_path)
        monkeypatch.setattr(module, "REPORT", tmp_path)
    monkeypatch.setattr(builder, "proposals", lambda: edits)
    monkeypatch.setattr(builder, "build", lambda full: rows)
    monkeypatch.setattr(
        builder, "initial_groups", lambda rs: {r["id"]: triplet(r) for r in rs}
    )
    builder.export()
    viewer.render()
    html = (tmp_path / "examples.html").read_text()
    assert "a </script> test" not in html
    data = json.loads(html.split('id="payload">')[1].split("</script>")[0])
    assert len(data["sft"]) == 3
    assert len(data["control"]) == len(data["reversal"]) == 4
    first = (tmp_path / "training.json").read_bytes()
    builder.export()
    assert (tmp_path / "training.json").read_bytes() == first
    (tmp_path / "sft.jsonl").write_text("{}\n")
    with pytest.raises(ValueError, match="changed"):
        viewer.render()


def test_only_recover_missing_verdicts():
    from complete_verdict import missing

    key = {"a": 1, "b": 2}
    assert missing(key, {"a": "F Wrong tense"}) == {"b": 2}
    for bad in ({}, {"a": "P", "b": "P"}, {"a": "?"}, {"other": "P"}):
        with pytest.raises(ValueError):
            missing(key, bad)
