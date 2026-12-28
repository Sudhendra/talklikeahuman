"""Use test doubles only. No account key or remote run needed."""

from datetime import date
from types import SimpleNamespace as Obj
import pytest
from talklikeahuman.train import engine
from talklikeahuman.train.codec import Encoded
from talklikeahuman.train.__main__ import main


def account():
    return dict(
        state="READY",
        quotas={"serverless-training-concurrent-runs": {"used": 0, "limit": 32}},
        inkling_sessions={"EXPIRED": 10},
    )


@pytest.mark.parametrize("reason", ["end", "full", "running", "state"])
def test_no_client_when_unavailable(reason):
    a = account()
    today = date(2026, 12, 28)
    if reason == "end":
        today = date(2027, 1, 8)
    if reason == "full":
        a["quotas"]["serverless-training-concurrent-runs"]["used"] = 32
    if reason == "running":
        a["inkling_sessions"]["ACTIVE"] = 1
    if reason == "state":
        a["state"] = "SUSPENDED"
    with pytest.raises(RuntimeError):
        with engine.session(None, "unused", a, today):
            pytest.fail()


@pytest.mark.parametrize("fail", ["create", "loop", "delete"])
def test_free_only_cleanup(fail):
    events = []

    class Service:
        training_session_id = "owned"

        def __init__(self, api_key, base_url):
            assert base_url == "https://api.fireworks.ai/training/v1/serverless"

        def create_lora_training_client(self, **kw):
            assert kw["training_tier"] == "free" and kw["base_model"] == engine.BASE
            assert kw["rank"] == kw["alpha"] == 32 and not kw["train_unembed"]
            events.append("create")
            if fail == "create":
                raise ValueError("create")
            return self

        def delete_training_session(self):
            events.append("delete")
            if fail == "delete":
                raise ValueError("delete")

        def close(self):
            events.append("close")

    with pytest.raises(ValueError, match=fail):
        with engine.session(
            Obj(FiretitanServiceClient=Service), "unused", account(), date(2026, 12, 28)
        ):
            if fail == "loop":
                raise ValueError("loop")
    assert events == ["create", "delete", "close"]


@pytest.mark.parametrize(
    "args",
    [
        ["sft"],
        ["compare", "--execute-free"],
        ["smoke"],
        ["plan", "--execute-free"],
        ["rehearse", "--execute-free"],
    ],
)
def test_explicit_only(monkeypatch, args):
    monkeypatch.setattr("sys.argv", ["train", *args])
    with pytest.raises(SystemExit):
        main()


def test_logprob_shift():
    s = Encoded((1, 2, 3, 4, 5), 3)

    def mock(seq):
        item = Obj(to_numpy=lambda: Obj(reshape=lambda _: seq))
        return Obj(loss_fn_outputs=[{"logprobs": item}])

    assert engine.scores(mock([-33, -80, -3, -4]), [s]) == [-7.0]
    for lp in ([], [-2, -1], [-1, -2, -3, float("nan")]):
        with pytest.raises(ValueError):
            engine.scores(mock(lp), [s])
    with pytest.raises(ValueError):
        engine.Loop(None, None, None).validation([])
