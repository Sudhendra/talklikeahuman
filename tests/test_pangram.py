import csv
import json
from pathlib import Path
import sys
import pytest

from talklikeahuman.core import digest
from talklikeahuman.train.plan import checked_subset
from talklikeahuman.train.pangram import BATCHES, batch_ids, original_pair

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


def test_failed_uploads_require_an_explicit_missing_side():
    with Path("reports/pangram/web-02.csv").open() as f:
        row = next(r for r in csv.DictReader(f) if r["review"] == "contrast")
    failed = dict(row, review="upload_failed")
    with pytest.raises(ValueError):
        decision(failed)
    with pytest.raises(ValueError):
        decision(dict(failed, draft_dashboard=""))
    for sides in [("draft",), ("original",), ("draft", "original")]:
        partial = {k: "" if k.startswith(sides) else v for k, v in failed.items()}
        assert decision(partial) == "pending"
        with pytest.raises(ValueError):
            decision(dict(partial, review="contrast"))
    with pytest.raises(ValueError):
        decision(
            dict(failed, original_words="", original_human_pct="", draft_ai_pct=101)
        )


def test_unassigned_share_never_enters_training():
    with Path("reports/pangram/web-02.csv").open() as f:
        row = next(r for r in csv.DictReader(f) if r["review"] == "contrast")
    row.update(draft_assisted_pct=99, draft_ai_pct=0, draft_human_pct=0)
    with pytest.raises(ValueError):
        decision(row)
    row.update(draft_unassigned_pct=1)
    assert decision(row) == "review_hold"
    row.update(draft_dashboard="Human", draft_human_pct=99, draft_assisted_pct=0)
    assert decision(row) == "no_contrast"
    with pytest.raises(ValueError):
        decision(dict(row, draft_human_pct=98, draft_unassigned_pct=2))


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
    from collections import Counter

    folder = Path("reports/pangram")
    selected = []
    counts = Counter()
    seen = set()
    for name in BATCHES:
        path = folder / f"{name}.csv"
        if not path.exists():
            ids = batch_ids(name)
            assert len(ids) == len(set(ids)) == 50 and not seen.intersection(ids)
            seen.update(ids)
            counts["pending"] += len(ids)
            continue
        with path.open() as f:
            rows = list(csv.DictReader(f))
        by_id = {r["family"]: r for r in rows}
        ids = list(by_id) if name == "web-01" else batch_ids(name)
        assert len(by_id) == len(rows) and set(by_id) == set(ids)
        assert not seen.intersection(ids)
        seen.update(ids)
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
    assert len(seen) == 260
    assert not seen.intersection(plan["sft_dev"] + plan["preference_dev"])


def test_standalone_pairs_use_original_world():
    source = dict(id="x", split="pilot", reference="The green bike.")
    candidates = {
        "codex": dict(
            eligible=True,
            votes=dict(codex="P", gemini="P"),
            text="The bicycle is green.",
        )
    }
    review = dict(source, candidates=candidates)
    meta = dict(
        family="x",
        role="verification failed",
        proposal=dict(stage="verification failed", edit=["attribute", "green", "red"]),
        source_hash=digest(source),
        review_digest=digest(candidates),
    )
    with pytest.raises(ValueError):
        original_pair(meta, source, review, set())
    pair = original_pair(meta, source, review, {"x"})
    row = pair[1]
    assert row["messages"][1]["content"] == source["reference"]
    assert row["messages"][0]["content"].endswith(candidates["codex"]["text"])
    manifest = dict(train_ids=["x"], train_digest=digest([row]))
    assert checked_subset([row], manifest, [], set(), {}, {"x": pair}) == [row]
    with pytest.raises(ValueError):
        checked_subset([row], manifest, [], {"x"}, {}, {"x": pair})
    with pytest.raises(ValueError):
        original_pair(dict(meta, role="context exclusion"), source, review, {"x"})
    with pytest.raises(ValueError):
        original_pair(meta, dict(source, reference="The red bike."), review, {"x"})
    candidates["codex"]["votes"]["gemini"] = "F"
    with pytest.raises(ValueError):
        original_pair(
            dict(meta, review_digest=digest(candidates)), source, review, {"x"}
        )
