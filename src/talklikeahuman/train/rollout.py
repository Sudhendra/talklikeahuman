"""One-shot evaluation from an active free run. Adapted from infer-climb sampler_client.py."""

import json
from collections import deque
from concurrent.futures import Future
from .account import confirm_run
from .codec import Codec
from ..core import REWRITE, digest, save
from ..data import instruction

STOP = "<|content_model_end_sampling|>"
SETTINGS = dict(max_tokens=1024, temperature=0.45, stop=[STOP])


def visible_text(raw):
    """Accept a single Inkling assistant text message or already-decoded plain text."""
    text = raw.strip().removesuffix(STOP).strip()
    start = "<|message_model|><|content_text|>"
    end = "<|end_message|>"
    if text.startswith(start) and text.endswith(end):
        text = text[len(start) : -len(end)].strip()
    # Never pass partial control messages or other channels to the detector.
    return "" if "<|" in text else text


def generate(service, trainer, client, sdk, snapshot, rows, out):
    codec = Codec()

    def active():
        return confirm_run(client, service.training_session_name, trainer.run_id)

    account = active()
    if (
        not snapshot.startswith(f"{account}/{trainer.run_id}/")
        or not snapshot.split("/")[-1]
    ):
        raise RuntimeError("Sampler snapshot outside this run")
    sampler = service.create_sampling_client(
        model_path=snapshot, training_client=trainer
    )
    expected = f"{service.training_session_name}/checkpoints/{snapshot}"
    if sampler.deployment_sampler.model != expected:
        raise RuntimeError("Unexpected sampler route")
    config = dict(
        model=snapshot,
        inputs=digest(rows),
        instruction=REWRITE,
        first_seed=42,
        settings=SETTINGS,
    )
    (out / "generation.json").write_text(json.dumps(config, indent=2) + "\n")
    predictions = []

    def submit(i, row):
        text = row["draft"]
        if not text.strip() or "<|" in text:
            raise ValueError("Invalid draft")
        _, ids = codec.render(instruction(text), True)
        if not ids or len(ids) + SETTINGS["max_tokens"] > 8192:
            raise ValueError("Invalid prompt length")
        params = sdk.SamplingParams(**SETTINGS, seed=42 + i)
        active()
        try:
            request = sampler.sample(
                prompt=sdk.ModelInput.from_ints(ids),
                num_samples=1,
                sampling_params=params,
            )
        except Exception as exc:
            request = Future()
            request.set_exception(exc)
        return i, row, len(ids), request

    def collect(pending):
        i, row, size, request = pending.popleft()
        try:
            response = request.result(timeout=600)
            (seq,) = response.sequences
            tokens = list(seq.tokens)
            output = visible_text(codec.tok.decode(tokens, skip_special_tokens=False))
            status = "ok"
            if seq.stop_reason != "stop":
                status = "truncated"
            elif not output:
                status = "invalid"
            result = dict(text=output, status=status, tokens_out=len(tokens))
        except Exception as exc:
            result = dict(text="", status="infra", error=type(exc).__name__)
            if len(rows) == 1:
                raise
        predictions.append(
            dict(
                id=row["id"],
                config=digest(config),
                draft_hash=digest(row["draft"]),
                seed=42 + i,
                tokens_in=size,
                **result,
            )
        )
        save(out / "predictions.jsonl", predictions)

    # Bound outstanding requests while persisting results in test order.
    pending = deque()
    try:
        for i, row in enumerate(rows):
            pending.append(submit(i, row))
            if len(pending) == 5:
                collect(pending)
    finally:
        while pending:
            collect(pending)
    return predictions
