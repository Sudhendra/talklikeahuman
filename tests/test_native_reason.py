import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import native_reason as reason


def test_checked_takes_the_last_text_and_skips_server_failures(tmp_path, monkeypatch):
    run = tmp_path / "run0"
    run.mkdir()

    def put(name, rows):
        (run / f"{name}.jsonl").write_text("".join(json.dumps(dict(id=i, status=s, text=t, thinking="why " + i, tokens=5)) + "\n" for i, s, t in rows))

    put("one check", [("a~0", "ok", "first fix"), ("b~0", "broken", "cut off"), ("c~0", "ok", "first fix"), ("d~0", "TimeoutError", "")])
    put("two checks", [("a~0", "ok", "second fix"), ("c~0", "TimeoutError", "first fix")])
    put("one check replies", [("a~0", "ok", "FIND: x"), ("b~0", "broken", ""), ("c~0", "ok", "FIND: y"), ("d~0", "TimeoutError", "")])
    put("two checks replies", [("a~0", "ok", "No slips."), ("c~0", "TimeoutError", "")])
    monkeypatch.setattr(reason, "RUN", tmp_path)

    got = reason.checked()
    assert set(got) == {"a~0", "b~0"}  # the server failed on the other two, so they are asked again
    assert got["a~0"]["text"] == "second fix" and [r["swaps"] for r in got["a~0"]["replies"]] == ["FIND: x", "No slips."]
    assert got["b~0"]["status"] == "broken"
