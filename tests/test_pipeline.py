from pathlib import Path
import json
import pytest
from talklikeahuman import core, eval, data


def test_fixtures(tmp_path):
    rows = eval.fixtures("benchmarks/fixtures.tsv")
    assert len(rows) == 24
    assert eval.run(rows, tmp_path) == eval.run(rows, tmp_path)
    for item, r in zip(rows, core.read(tmp_path / "audits.jsonl"), strict=True):
        if item["expected"] == "clean":
            assert not r["flags"]
        else:
            assert item["expected"] in r["flags"]


def test_replay_does_not_contact_provider(monkeypatch, tmp_path):
    monkeypatch.setattr(
        eval, "local", lambda *a, **k: pytest.fail("unexpected request")
    )
    rows = [
        dict(id="a", draft="x", text=""),
        dict(id="b", draft="y", text="p", status="truncated"),
    ]
    assert eval.run(rows, tmp_path)["statuses"] == {"empty": 1, "truncated": 1}
    with pytest.raises(ValueError):
        eval.run(rows, tmp_path, provider="paid")
    rows[0]["draft"] = "changed"
    with pytest.raises(ValueError, match="stale"):
        eval.run(rows, tmp_path)


def test_failure_and_resume(monkeypatch, tmp_path):
    def timeout(*args, **kwargs):
        raise TimeoutError("timed out")

    monkeypatch.setattr(eval, "local", timeout)
    items = core.read("benchmarks/dev.jsonl")
    result = eval.run(items, tmp_path, "local")
    assert result["statuses"] == {"infra": 12} and not result["unflagged"]
    monkeypatch.setattr(eval, "local", lambda *a, **k: pytest.fail("repeat request"))
    assert eval.run(items, tmp_path, "local") == result


def test_dev_and_blind(tmp_path):
    items = core.read("benchmarks/dev.jsonl")
    a = core.read("reports/dev/predictions.jsonl")
    assert sum(eval.twins(items, a).values()) == 4
    eval.run(items, tmp_path, "copy")
    b = core.read(tmp_path / "predictions.jsonl")
    eval.blind(items, a, b, tmp_path)
    key = core.read(tmp_path / "key.jsonl")
    packet = core.read(tmp_path / "packet.jsonl")
    with pytest.raises(ValueError):
        eval.compare(packet, key)
    swaps = {k["code"]: k["swap"] for k in key}
    for row in packet:
        assert "id" not in row
        swap = swaps[row["code"]]
        row.update(
            choice="left" if swap else "right",
            left_factual=swap,
            right_factual=not swap,
        )
    assert eval.compare(packet, key) == dict(
        families=6, fidelity_delta=[1] * 3, b_preference=[1] * 3
    )
    with pytest.raises(ValueError):
        eval.compare(packet[:-1], key)


def test_overlap():
    a = "It was a cold morning in the mountains by the lake."
    data.audit_overlap({"a": [a, a], "b": ["Another example"]})
    for b in (a.upper(), a + " I had a coat."):
        with pytest.raises(ValueError):
            data.audit_overlap({"a": [a], "b": [b]})


def test_pair_direction():
    c = core.read("reports/pilot/control.jsonl")
    r = core.read("reports/pilot/reversal.jsonl")
    s = core.read("reports/pilot/sft.jsonl")
    data.validate(s, c, r)
    with pytest.raises(ValueError):
        data.validate([c[0]], c, r)
    with pytest.raises(ValueError):
        data.validate(s, c, c)
    assert len(s) == 13 and len(c) == len(r) == 13


def test_cache_and_review():
    src = core.sources("pilot/sources.tsv")
    rows = core.read("pilot/drafts.jsonl") + core.read("pilot/light.jsonl")
    meta = json.loads(Path("pilot/provenance.json").read_text())
    assert data.review_hash(rows) == meta["review_hash"]
    assert len(src) == 25 and len(rows) == 100
    rows[0]["text"] = "replacement"
    assert data.review_hash(rows) != meta["review_hash"]


def test_build(tmp_path):
    raw = {
        "instruction": "test",
        "items": [
            {
                "draft": "reserved",
                "source": {"text": "archived"},
                "id": "test",
                "replies": {},
            }
        ],
    }
    path = tmp_path / "fake.json"
    path.write_text(json.dumps(raw))
    import hashlib

    metadata = dict(count=1, sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    (tmp_path / "manifest.json").write_text(json.dumps(metadata))
    core.save(tmp_path / "dev.jsonl", [])
    result = data.build(Path("pilot"), tmp_path, path, tmp_path)
    assert result["accepted_by_prompt"] == [1, 7, 17, 7]
    for name in ("sft", "reversal", "control", "audit", "selection"):
        assert core.read(tmp_path / f"{name}.jsonl") == core.read(
            f"reports/pilot/{name}.jsonl"
        )
    path.write_text("{}")
    with pytest.raises(ValueError, match="hash mismatch"):
        eval.prose(path, metadata)


def test_generate(monkeypatch, tmp_path):
    path = tmp_path / "drafts"

    def fake(prompt, seed, port):
        return dict(text="draft", status="ok")

    monkeypatch.setattr(core, "local", fake)
    core.generate("pilot/sources.tsv", path)
    assert len(core.read(path)) == 50
    monkeypatch.setattr(core, "local", lambda *a: pytest.fail("cache miss"))
    core.generate("pilot/sources.tsv", path)
    with pytest.raises(ValueError, match="cache mismatch"):
        core.generate("pilot/sources.tsv", path, seed=7)


def test_offline_exchange(tmp_path):
    folder = Path("pilot")
    requests = tmp_path / "requests.jsonl"
    data.packet(folder, requests)
    rows = core.read(requests)
    assert len(rows) == 100
    with pytest.raises(ValueError, match="invalid response"):
        data.prepare_review(folder, tmp_path, requests, "demo")
    for x in rows:
        x["text"] = "fictional output"
    core.save(requests, rows)
    data.prepare_review(folder, tmp_path, requests, "demo")
    assert len(core.read(tmp_path / "drafts.jsonl")) == 50
    with pytest.raises(ValueError, match="overwrite"):
        data.prepare_review(folder, tmp_path, requests, "demo")
    with pytest.raises(ValueError, match="provenance"):
        data.build(tmp_path, tmp_path, tmp_path)
