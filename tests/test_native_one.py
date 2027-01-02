import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import native_one as one


def test_own_rewrites_are_unused_and_copy_little(monkeypatch):
    draft = "The cook bought two sacks of potatoes on Friday and they were gone by noon."
    rows = [dict(code=c, draft=draft, first=t) for c, t in (("a~0", "By noon nothing was left of Friday's two sacks."), ("a~1", draft), ("b~0", "Both sacks went before lunch."))]
    asked = []
    monkeypatch.setattr(one.reason, "tries", lambda line: asked.append(line) or dict(a=rows[:2], b=rows[2:]))
    one.use("voice")
    try:
        assert [r["code"] for r in one.own({"b~0"})] == ["a~0"]  # one is the draft itself, one is already an example
        assert asked == [9.0]
    finally:
        one.use("one")


def test_the_first_run_keeps_its_frozen_settings():
    import json

    plan = json.loads(one.PLAN.read_text())
    assert json.loads(json.dumps(one.TRAIN)) == plan["train"] and one.RULES == plan["rules"]
    assert one.VOICE["weights"]["patched"] == 1.0 and one.ONE["weights"]["patched"] == 3.0
