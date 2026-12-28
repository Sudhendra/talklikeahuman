"""No live service access. Verify the free-only checkpoint boundary."""

from types import SimpleNamespace as Obj

import pytest

from talklikeahuman.core import read
from talklikeahuman.train import rollout
from talklikeahuman.train.account import BASE, confirm_run

SESSION = "accounts/a/trainingSessions/ts-123"
RUN = "run-456"
CHECKPOINT = f"a/{RUN}/sft-eval"


def control(**changes):
    record = dict(
        name=f"accounts/a/trainingRuns/{RUN}",
        state="READY",
        sourceTrainingSessionId="ts-123",
        trainingTier="free",
        baseModel=BASE,
    )
    record.update(changes)
    session = dict(name=SESSION, state="READY")

    def get(name):
        data = session if name == SESSION else record
        return Obj(raise_for_status=lambda: Obj(json=lambda: data))

    return Obj(get=get, session=session)


@pytest.mark.parametrize(
    "change",
    [
        dict(state="EXPIRED"),
        dict(trainingTier="paid"),
        dict(trainingTier=None),
        dict(baseModel="other"),
        dict(sourceTrainingSessionId="ts-999"),
    ],
)
def test_refuse_unverified_run(change):
    with pytest.raises(RuntimeError):
        confirm_run(control(**change), SESSION, RUN)


def test_one_attempt_and_session_expiry(tmp_path, monkeypatch):
    client = control()
    calls = []
    rows = [dict(id=str(i), draft="A short draft.") for i in range(3)]
    codec = Obj(
        render=lambda msgs, gen: ("", [1, 2]),
        tok=Obj(decode=lambda *a, **k: "Rewrite." + rollout.STOP),
    )
    monkeypatch.setattr(rollout, "Codec", lambda: codec)

    def sample(prompt, num_samples, sampling_params):
        assert prompt == [1, 2] and num_samples == 1
        calls.append(sampling_params.seed)
        if len(calls) == 2:
            client.session["state"] = "EXPIRED"
            raise TimeoutError()
        return Obj(
            result=lambda timeout: Obj(sequences=[Obj(tokens=[3], stop_reason="stop")])
        )

    trainer = Obj(run_id=RUN)

    def bind(model_path, training_client):
        assert model_path == CHECKPOINT and training_client is trainer
        return Obj(
            deployment_sampler=Obj(model=f"{SESSION}/checkpoints/{CHECKPOINT}"),
            sample=sample,
        )

    service = Obj(training_session_name=SESSION, create_sampling_client=bind)
    sdk = Obj(ModelInput=Obj(from_ints=list), SamplingParams=Obj)
    for path in ["a/run-7/other", "a/run-456/", BASE]:
        with pytest.raises(RuntimeError, match="outside"):
            rollout.generate(service, trainer, client, sdk, path, rows, tmp_path)
    with pytest.raises(RuntimeError, match="EXPIRED"):
        rollout.generate(service, trainer, client, sdk, CHECKPOINT, rows, tmp_path)
    assert calls == [42, 43]
    saved = read(tmp_path / "predictions.jsonl")
    assert [(r["id"], r["status"], r["text"]) for r in saved] == [
        ("0", "ok", "Rewrite."),
        ("1", "infra", ""),
    ]


def test_export_keeps_every_id_and_never_replaces_failed_results(monkeypatch):
    from pathlib import Path

    monkeypatch.syspath_prepend(str(Path("scripts").resolve()))
    from export_original30 import prepare
    from talklikeahuman.core import REWRITE, digest

    rows = [dict(id=f"o{i}", draft="A fresh draft. " * 30) for i in range(4)]
    config = dict(inputs=digest(rows), instruction=REWRITE, first_seed=42)
    outputs = [
        dict(
            id=r["id"],
            draft_hash=digest(r["draft"]),
            config=digest(config),
            seed=42 + i,
            text="A short output." if i == 1 else "Complete output. " * 30,
            status=status,
        )
        for i, (r, status) in enumerate(
            zip(rows, ["ok", "ok", "infra", "truncated"], strict=True)
        )
    ]
    files, audits = prepare(rows, outputs, config)
    assert len(files) == 5 and files["o0-inkling.txt"] == outputs[0]["text"]
    assert [r["status"] for r in audits] == ["ok", "too_short", "infra", "truncated"]
    for bad in [
        outputs[:2],
        outputs[::-1],
        [dict(outputs[0], draft_hash="changed"), *outputs[1:]],
    ]:
        with pytest.raises(ValueError):
            prepare(rows, bad, config)


def test_transient_status_read_is_retried(monkeypatch):
    httpx = pytest.importorskip("httpx")
    client = control()
    fetch = client.get
    calls = []

    def get(name):
        calls.append(name)
        if len(calls) == 1:
            raise httpx.ReadTimeout("brief outage")
        return fetch(name)

    client.get = get
    monkeypatch.setattr("time.sleep", lambda _: None)
    assert confirm_run(client, SESSION, RUN) == "a"
    assert len(calls) == 3


def test_ordered_sft_submissions(monkeypatch, tmp_path):
    from talklikeahuman.train.engine import Loop

    events = []

    def submit(name):
        events.append(name)
        return Obj(result=lambda: events.append("done-" + name))

    trainer = Obj(
        forward_backward=lambda data, loss: submit("batch" + str(data[0])),
        optim_step=lambda params: submit("update"),
    )
    loop = Loop(trainer, Obj(AdamParams=Obj), tmp_path)
    monkeypatch.setattr(loop, "validation", lambda batches: {"nll": 1})
    batches = [[Obj(response=i, datum=lambda sdk, i=i: i)] for i in (1, 2)]
    loop.sft(batches, [])
    expected = ["batch1", "update", "batch2", "update"]
    assert events == expected + ["done-" + x for x in expected]
    assert [r.get("step") for r in read(tmp_path / "events.jsonl")] == [
        None,
        1,
        2,
        None,
    ]


def test_inkling_text_envelope():
    text = "The museum will open at ten on Saturday."
    start = "<|message_model|><|content_text|>"
    end = "<|end_message|>"
    for suffix in ("", rollout.STOP):
        assert rollout.visible_text(start + text + end + suffix) == text
    assert rollout.visible_text(start + text) == ""
    assert rollout.visible_text(start + text + end + start + text + end) == ""
    assert rollout.visible_text("<|message_model|><|content_thinking|>test" + end) == ""


def test_scan_only_collapses_identical_bytes(tmp_path, monkeypatch):
    from pathlib import Path

    monkeypatch.syspath_prepend(str(Path("scripts").resolve()))
    from export_original30 import write_documents

    files = {
        "a-draft.txt": "Same.",
        "a-inkling.txt": "Same.",
        "b-draft.txt": "same.",
        "b-inkling.txt": "same. ",
    }
    rows = write_documents(files, tmp_path)
    assert len(rows) == 4 and rows[1][-1] == "a-draft.txt"
    assert len(list((tmp_path / "pangram-unique").glob("*.txt"))) == 3
    for name, *_, scan in rows:
        assert (tmp_path / "pangram" / name).read_bytes() == (
            tmp_path / "pangram-unique" / scan
        ).read_bytes()
