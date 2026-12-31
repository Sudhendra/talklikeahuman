import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import race
import race_pod


def test_prompts_follow_the_model_cards():
    eco = race_pod.prompt("ecohuman-1", " a draft\n")
    assert eco.startswith("[INST] Rewrite the following draft") and eco.endswith("Output only the rewrite.\n\na draft[/INST] ")
    assert race_pod.prompt("smaug-12b", "a {odd} draft").endswith("Text:\na {odd} draft")
    assert race_pod.prompt("humanizer-12b", "d", dict(instr="I", sep="|")) == "I\n\nd|"
    assert race_pod.room("ecohuman-1", "w " * 10) == 380 and race_pod.room("ecohuman-1", "w " * 240) == 820


def test_machine_is_deleted_when_the_race_breaks(monkeypatch, tmp_path):
    calls = []

    def fake(*args, **kw):
        calls.append(args)
        if args[:3] == ("runpodctl", "pod", "create"):
            return json.dumps(dict(id="p1"))
        if args[:3] == ("runpodctl", "ssh", "info"):
            raise subprocess.CalledProcessError(1, "x")
        return "[]"

    monkeypatch.setattr(race, "sh", fake)
    monkeypatch.setattr(race.time, "sleep", lambda s: None)
    monkeypatch.setattr(race, "RUN", tmp_path)
    monkeypatch.setattr(race, "SETS", ())
    with pytest.raises(RuntimeError):
        race.race(1, 1)
    assert ("runpodctl", "pod", "delete", "p1") in calls
