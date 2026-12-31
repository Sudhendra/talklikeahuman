import json

import native_round as r


def rows(counts):
    return [dict(code=f"{g}{i}~0", id=f"{g}{i}", genre=g, signal=float(i)) for g, n in counts.items() for i in range(n)]


def test_balance_caps_every_kind_and_keeps_the_best():
    got = r.balance(rows(dict(zip("abcdefgh", (40, 5, 5, 5, 5, 5, 5, 5)))))
    kinds = [x["genre"] for x in got]
    assert max(map(kinds.count, set(kinds))) <= r.SHARE * len(got)
    assert {x["signal"] for x in got if x["genre"] == "a"} == {39.0, 38.0, 37.0, 36.0, 35.0, 34.0}


def test_balance_takes_two_per_draft_and_handles_nothing():
    many = [dict(code=f"{g}~{k}", id=g, genre=g, signal=k) for g in "abcdefgh" for k in range(5)]
    got = r.balance(many)
    assert len(got) == 16 and {x["signal"] for x in got} == {3, 4}
    assert r.balance([]) == []


def test_cut_is_the_lowest_of_the_top(tmp_path, monkeypatch):
    for name, data in (("TEXTS", [dict(code=str(i), group="hard" if i < 5 else "rivals") for i in range(8)]), ("SCORES", [dict(code=str(i), pg41_logit=i) for i in range(8)])):
        path = tmp_path / name
        path.write_text("".join(json.dumps(x) + "\n" for x in data))
        monkeypatch.setattr(r.human_signal, name, path)
    assert r.cut(2) == 3


def test_check_hides_the_copy_and_applies_the_rule(tmp_path, monkeypatch):
    monkeypatch.setattr(r, "RUN", tmp_path)
    monkeypatch.setattr(r, "cut", lambda top: 0)
    monkeypatch.setattr(r, "sources", lambda: {f"d{i}": "the draft text goes here" for i in range(6)})
    (tmp_path / "train").mkdir()
    made = [dict(condition=c, id=f"d{i}", status="ok", text=f"{c} {i}") for c in ("before", "round1") for i in range(6)]
    (tmp_path / "train/samples.jsonl").write_text("".join(json.dumps(x) + "\n" for x in made))
    r.check_texts()
    (tmp_path / "check-scores.jsonl").write_text("".join(json.dumps(dict(code=x["code"], pg41_logit=1)) + "\n" for x in r.read(tmp_path / "check-texts.jsonl")))
    # Astra finds every new rewrite faithful and only the first old one.
    monkeypatch.setattr(r.native_prefer, "reading", lambda k, items, workers: {c: dict(faithful=v["rewrite"].startswith("round1") or v["rewrite"] == "before 0", differences=[]) for c, v in items.items()})
    r.check(1)
    out = json.loads((tmp_path / "check.json").read_text())
    assert (out["before"]["both"], out["round1"]["both"], out["better"]) == (1, 6, True)
