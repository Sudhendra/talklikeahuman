"""Scale checks run without the local corpus, a service account or network access."""

import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path("scripts").resolve()))
import run_scale as run
import scale_review as review
from score_scale import measure, interval


def source(i):
    return dict(
        id=f"p{i:03}",
        split="pilot",
        reference="I will watch the blue bird fly away.",
        audit=i % 5 == 0,
        old="blue",
    )


def test_unreviewed_and_incomplete():
    draft = "I will watch the blue bird fly off."
    item = measure(source(1), draft, {})
    assert item["surface"] and item["eligible"] is None and item["both"] is None
    with pytest.raises(ValueError):
        measure(source(0), draft, {"codex": "P"})
    with pytest.raises(ValueError):
        measure(source(1), draft, {"codex": "P", "gemini": "P"})
    votes = {"codex": "P", "gemini": "P"}
    assert measure(source(0), draft, votes)["eligible"]
    assert not measure(source(0), draft.replace("blue", "aqua"), votes)["eligible"]
    assert not measure(source(0), source(0)["reference"], votes)["eligible"]
    assert not measure(source(0), draft, dict(votes, gemini="F Direction lost"))[
        "eligible"
    ]


def test_packet_masking_and_binding(monkeypatch, tmp_path):
    rows = [source(i) for i in range(50)]
    monkeypatch.setattr(run, "RUN", tmp_path)
    monkeypatch.setattr(run, "frozen", lambda: rows)
    monkeypatch.setattr(review, "frozen", lambda: rows)
    for i in range(5):
        for m, d in zip(run.MODELS, "ab", strict=True):
            tasks, prompt = run.generation(m, i)
            assert len(tasks) == 10
            key = run.digest([run.MODELS[m], prompt])[:12]
            (tmp_path / f"gen-{m}-{i:02}-{key}.json").write_text(
                json.dumps({x: d + x for x in tasks})
            )
    k, p = review.review("codex", 0)
    assert len(k) == 10 and len(set(x for v in k.values() for x in v)) == 20
    assert all(int(x[0][1:]) % 5 == 0 for val in k.values() for x in val)
    assert not any(m in p.lower() for m in run.MODELS)
    assert review.review("gemini", 0)[1] != p
    assert review.review("codex", 0)[1] == p
    with pytest.raises(FileNotFoundError):
        run.result("judge", "codex", 0)
    rows[0]["reference"] = "changed"
    with pytest.raises(FileNotFoundError):
        review.review("codex", 0)


@pytest.mark.parametrize("bad", [["P"], ["P", "G"], ["P", 4], "PP", ["P", "P", "P"]])
def test_invalid_grades(bad):
    with pytest.raises(ValueError):
        review.validate({"x00": bad})


def test_paired_resampling():
    rows = [
        dict(
            audit=True, candidates={"gemini": {"both": True}, "codex": {"both": False}}
        )
    ] * 100
    assert interval(rows, "both") == [100, 100, 100]


def test_full_review_is_disjoint_extension(monkeypatch):
    rows = [source(i) for i in range(500)]
    monkeypatch.setattr(review, "frozen", lambda: rows)
    monkeypatch.setattr(
        review,
        "result",
        lambda stage, m, j: (None, {r["id"]: m for r in rows[j * 10 : j * 10 + 10]}),
    )
    for judge in run.MODELS:
        batches = [review.review(judge, i)[0] for i in range(50)]
        for wave, initial in [(batches[:10], True), (batches[10:], False)]:
            observed = [
                x for packet in wave for choices in packet.values() for x in choices
            ]
            assert sorted(observed) == sorted(
                (r["id"], m) for r in rows if r["audit"] == initial for m in run.MODELS
            )
