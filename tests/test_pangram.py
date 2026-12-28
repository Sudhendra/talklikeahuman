import csv
from pathlib import Path
import sys
import pytest

from talklikeahuman.core import digest
from talklikeahuman.train.plan import checked_subset

sys.path.insert(0, str(Path("scripts").resolve()))
from build_pangram import decision, results
from web_batch import codex_ids


def test_first_batch():
    with Path("reports/pangram/web-01.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert {r["family"] for r in rows if decision(r) == "train"} == {
        "p438",
        "p224",
        "p134",
        "p287",
    }
    row = next(r for r in rows if decision(r) == "train")
    assert decision(dict(row, original_human_pct=99)) == "no_contrast"
    assert decision(dict(row, review="pending")) == "review_hold"
    assert (
        decision(
            dict(
                row,
                draft_human_pct=100,
                draft_ai_pct=0,
                draft_assisted_pct=0,
                draft_dashboard="Human",
            )
        )
        == "no_contrast"
    )
    with pytest.raises(ValueError):
        decision(dict(row, draft_ai_pct=101))


def test_fresh_codex_families():
    ids = Path("reports/pangram/web-02.txt").read_text().split()
    with Path("reports/pangram/web-01.csv").open() as f:
        old = {r["family"] for r in csv.DictReader(f)}
    pool = {i: ({"selection": {"generator": "codex"}}, {}) for i in ids}
    assert codex_ids(pool, old, ids) == ids
    with pytest.raises(ValueError):
        codex_ids(pool, {ids[0]}, ids)
    with pytest.raises(ValueError):
        codex_ids(pool, old, ids[1:] + ids[1:2])
    pool[ids[0]][0]["selection"]["generator"] = "gemini"
    with pytest.raises(ValueError):
        codex_ids(pool, old, ids)


def test_matching_by_id(tmp_path):
    meta = dict(domain="ux", selection={"generator": "codex"})
    pool = {"a": (meta, {}), "b": (meta, {})}
    path = tmp_path / "scores.csv"
    header = "family,domain,generator\n"
    path.write_text(header + "b,ux,codex\na,ux,codex\n")
    assert results(path, list(pool), pool)["a"]["domain"] == "ux"
    for extra in ["", "a,ux,codex\n", "b,ux,gemini\n", "c,ux,codex\n"]:
        path.write_text(header + "a,ux,codex\n" + extra)
        with pytest.raises(ValueError):
            results(path, list(pool), pool)


def test_sft_subset():
    rows = [{"family": "a", "messages": []}]
    manifest = dict(train_ids=["a"], train_digest=digest(rows))
    meta = {"a": dict(selection={"generator": "codex"})}
    assert checked_subset(rows, manifest, rows, set(), meta) == rows
    with pytest.raises(ValueError):
        checked_subset(rows, manifest, rows, {"a"}, meta)
    with pytest.raises(ValueError):
        checked_subset(
            [dict(rows[0], messages=["changed"])], manifest, rows, set(), meta
        )


def test_published_training_selection():
    import json
    from collections import Counter

    folder = Path("reports/pangram")
    selected = []
    counts = Counter()
    for name in ("web-01", "web-02"):
        with (folder / f"{name}.csv").open() as f:
            rows = list(csv.DictReader(f))
        by_id = {r["family"]: r for r in rows}
        ids = (
            list(by_id)
            if name == "web-01"
            else (folder / "web-02.txt").read_text().split()
        )
        assert len(by_id) == len(rows) and set(by_id) == set(ids)
        for fid in ids:
            status = decision(by_id[fid])
            counts[status] += 1
            if status == "train":
                selected.append(fid)
    manifest = json.loads((folder / "training.json").read_text())
    plan = json.loads((folder / "inkling.json").read_text())
    assert counts == manifest["counts"]
    assert manifest["train_ids"] == selected
    assert plan["sft"]["sequences"] == len(set(selected)) == len(selected)
    assert plan["pangram_sft_digest"] == manifest["train_digest"]
    assert not set(selected).intersection(plan["sft_dev"] + plan["preference_dev"])
