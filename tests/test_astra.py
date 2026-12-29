import json

import pytest


@pytest.fixture()
def pilot(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend("scripts")
    import astra

    drafts = {"a01": "original one " * 35, "a02": "original two " * 35}
    monkeypatch.setattr(astra, "start", lambda root: drafts)
    astra.dump(tmp_path / "claims.json", drafts)
    for k, v in drafts.items():
        astra.write_once(tmp_path / "texts" / f"{k}-draft.txt", v)

    def fake(root, name, tasks, execute):
        for item in tasks.values():
            assert ("pangram" in item) == name.startswith("f")
        return {k: f"{k} {name} " * 35 for k in tasks}

    monkeypatch.setattr(astra, "astra", fake)
    return astra, tmp_path


def scan(a, root, name, human=0):
    a.record(root, name, 70, 100 - human, 0, human, "", "Pangram 4.2", 1)


def test_feedback_replay_and_control(pilot):
    a, root = pilot
    for k in ["a01", "a02"]:
        scan(a, root, k + "-draft")
    assert a.advance(root, "f") == ["a01-f1", "a02-f1"]
    scan(a, root, "a01-f1", 100)
    assert a.advance(root, "f") == ["a02-f1"]
    scan(a, root, "a02-f1")
    assert a.advance(root, "f") == ["a02-f2"]
    scan(a, root, "a02-f2")
    assert a.advance(root, "f") == ["a02-f3"]
    scan(a, root, "a02-f3", 100)
    assert a.advance(root, "c") == ["a01-c1", "a02-c3"]
    assert not (root / "texts/a01-c2.txt").exists()
    scan(a, root, "a01-c1")
    scan(a, root, "a02-c3")
    items = a.candidates(root)
    key = a.blind(root, items)
    assert len(key) == 8
    assert "Pangram" not in (root / "review.txt").read_text()
    a.dump(
        root / "ratings.json",
        {
            k: dict(faithful=v != "a01-f1", readable=True, reason="checked")
            for k, v in key.items()
        },
    )
    result = a.score(root)
    assert result["preview_sft"] == 1 and result["preview_contrasts"] == 2
    assert result["c"]["joint"] == 0 and result["f"]["joint"] == 1
    assert json.loads((root / "preview.sft.jsonl").read_text())["family"] == "a02"
    with pytest.raises(ValueError, match="Held-out"):
        a.exports(items, "train", {"a01", "a02"})


def test_report_integrity(pilot, monkeypatch):
    a, root = pilot
    scan(a, root, "a01-draft")
    with pytest.raises(ValueError, match="Reuse"):
        scan(a, root, "a01-draft")
    monkeypatch.setattr(a, "BUDGET", 1)
    with pytest.raises(ValueError, match="Budget"):
        scan(a, root, "a02-draft")
    (root / "texts/a01-draft.txt").write_text("different")
    with pytest.raises(ValueError, match="drift"):
        a.reports(root)
