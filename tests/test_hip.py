"""Pair filtering and rewrite chains. No network."""

import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace as Obj

import pytest

spec = importlib.util.spec_from_file_location("hip", Path(__file__).parents[1] / "scripts/hip.py")
hip = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hip)

AI = "In 2008 the club, led by Maria Lopez, relocated to a larger ground outside the city."
HUMAN = "The club moved to a bigger ground just outside the city in 2008 under Maria Lopez."


def row(human=HUMAN, score=10):
    return dict(text=human, paraphrased_text=AI, gpt5_nano_semantic_score=score)


@pytest.mark.parametrize(
    "item,reason",
    [
        (row(), None),
        (row(score=8), "meaning score"),
        (row(HUMAN + " It won."[:3]), None),
        (row(HUMAN.replace("2008", "2009")), "number missing from input"),
        (row(HUMAN.replace("the city", "old York and Leeds")), "names missing from input"),
        (row("The club moved."), "length"),
        (row(HUMAN + " [citation needed]"), "markup"),
        (row(AI), "copied phrasing"),
    ],
)
def test_filter(item, reason):
    assert hip.reject(item) == reason


def test_chains_feed_forward_and_stop_when_truncated(tmp_path):
    prompts, checks = [], []

    def sample(prompt, num_samples, sampling_params):
        prompts.append(prompt)
        stop = "length" if "bad" in prompt else "stop"
        result = Obj(sequences=[Obj(tokens=[prompt + "+"], stop_reason=stop)])
        return Obj(result=lambda timeout: result)

    codec = Obj(
        render=lambda m, g: ("", m[0]["content"].split("\n\n", 1)[1]),
        tok=Obj(decode=lambda t, skip_special_tokens: t[0]),
    )
    sdk = Obj(SamplingParams=lambda **k: Obj(**k), ModelInput=Obj(from_ints=lambda x: x))
    rows = [dict(id="a", draft="good"), dict(id="b", draft="bad")]
    spec = dict(name="x", temperature=1.0, seeds=1, passes=3)
    hip.sample(Obj(sample=sample), sdk, codec, lambda: checks.append(1), rows, spec, tmp_path, lambda *a, **k: None)
    assert prompts == ["good", "bad", "good+", "good++"]
    assert len(checks) == len(prompts)
    saved = [json.loads(x) for x in (tmp_path / "samples.jsonl").read_text().splitlines()]
    assert [r["status"] for r in saved] == ["ok", "truncated", "ok", "ok"]


def test_blind_packet_uses_only_final_hot_drafts():
    from hip_rank import packet

    row = dict(status="ok", seed=1, step=1, score=0.0, text="one two three four")
    rows = [
        dict(row, id="hip-1", condition="held-hot"),
        dict(row, id="a01", condition="early-hot"),
        dict(row, id="a01", condition="final-hot", text="too short"),
        dict(row, id="a01", condition="final-hot"),
    ]
    batches, key = packet(rows, {"a01": "one two three four"})
    assert len(batches) == 1 and len(key) == 1
    assert "score" not in batches[0]


def test_hit_rate_assignment_is_neutral_and_reuses_scans():
    from hip_rate import assign

    rows = [
        dict(status="ok", id="a01", seed=s, step=t, condition=c, text=f"{c} {t} {s}")
        for c, t in (("early-hot", 1), ("final-hot", 1), ("final-hot", 2), ("held-hot", 1))
        for s in range(4)
    ]
    items = assign(rows, {"final-hot 1 2": "Human"})
    assert len(items) == 8 and sorted(r["arm"] for r in items.values()) == ["early"] * 4 + ["final"] * 4
    assert [r["text"] for r in items.values() if r["prior"]] == ["final-hot 1 2"]
    assert items == assign(rows, {"final-hot 1 2": "Human"})
