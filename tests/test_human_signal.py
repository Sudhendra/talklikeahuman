import json

import human_signal as h


def test_auc():
    assert h.auc([(2, True), (1, False)]) == 1
    assert h.auc([(1, True), (1, False)]) == 0.5
    assert h.auc([(1, True)]) is None


def test_report_uses_the_hard_drafts_and_the_pangram_head(tmp_path, monkeypatch):
    texts, scores = [], []
    for g, sign in (("hard", 1), ("rivals", -1)):
        for i in range(12):
            human = i % 2 == 0
            texts.append(dict(code=f"{g}-{i}", group=g, id=f"d{i // 2}", text="t", human=human, label="", copied=0.1 * (i % 3)))
            scores.append(dict(code=f"{g}-{i}", pg41_logit=sign * (1 if human else -1), gz5_logit=0, p_origin_human=0.5, passes_pg41=human))
    for name, rows in (("TEXTS", texts), ("SCORES", scores)):
        path = tmp_path / name
        path.write_text("".join(json.dumps(r) + "\n" for r in rows))
        monkeypatch.setattr(h, name, path)
    monkeypatch.setattr(h, "RUN", tmp_path)
    h.report()
    out = json.loads((tmp_path / "result.json").read_text())
    assert out["pass"] and out["hard"]["auc"]["pangram"] == 1 and out["rivals"]["auc"]["pangram"] == 0
    assert out["hard"]["auc"]["gptzero"] == 0.5
