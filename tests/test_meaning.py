import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
from meaning import at, auc, bar, lesson


def test_bar_and_counts():
    rows = [dict(score=-i, keeps=i < 10 or i == 30) for i in range(40)]
    cut = bar(rows)
    assert cut == -10 and at(rows, cut) == dict(accepted=11, right=10, precision=0.909, found=0.909)
    assert bar([dict(score=0, keeps=False)] * 20) is None and at(rows, None)["accepted"] == 0
    assert auc([dict(score=1, keeps=True), dict(score=0, keeps=False)]) == 1


def test_lesson_prefers_bad_rewrites_of_the_same_draft():
    rows = [dict(id="g", group="a", set="train", keeps=True)]
    rows += [dict(id=f"b{i}", group="a" if i < 2 else "z", set="train", keeps=False) for i in range(9)]
    rows += [dict(id="d", group="q", set="dev", keeps=True)]
    assert sorted(r["id"] for r in lesson(rows)) == ["b0", "b1", "g"]
