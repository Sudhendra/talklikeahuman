"""Inkling adaptation of infer-climb fireworks_smoke.py and fireworks_sft.py (Apache-2.0)."""

from dataclasses import dataclass
from pathlib import Path
import math
import json
import hashlib
import random
import re

REV = "885d78bfca61a7e9a498e33cfa7ad35850533b8c"
FILES = {
    "tokenizer.json": "7f332727f9a3f093dd452a39cc978e6757627e5dad1b0673aa4e75174f236dd6",
    "chat_template.jinja": "53a9035f3255945704b5857657cfb00c1165090c0641c4f782a0cbf268cc16dc",
}
CACHE = (
    Path.home()
    / ".cache/huggingface/hub/models--thinkingmachines--Inkling-2-Small/snapshots"
    / REV
)
_GENERATION_TAG_RE = re.compile(r"\{%-?\s*(?:end)?generation\s*-?%\}")


@dataclass(frozen=True)
class Encoded:
    ids: tuple[int, ...]
    prompt: int

    @property
    def response(self):
        return len(self.ids) - self.prompt

    def datum(self, sdk):
        import numpy as np

        tensor = sdk.TensorData.from_numpy
        return sdk.Datum(
            model_input=sdk.ModelInput.from_ints(list(self.ids[:-1])),
            loss_fn_inputs={
                "target_tokens": tensor(np.asarray(self.ids[1:], dtype=np.int64)),
                "weights": tensor(
                    np.asarray(
                        [0.0] * (self.prompt - 1) + [1.0] * self.response,
                        dtype=np.float32,
                    )
                ),
            },
        )


class Codec:
    def __init__(self, path=CACHE):
        from tokenizers import Tokenizer
        from jinja2.sandbox import ImmutableSandboxedEnvironment

        for f, h in FILES.items():
            if hashlib.sha256((path / f).read_bytes()).hexdigest() != h:
                raise ValueError("Inkling tokenizer revision mismatch")
        self.tok = Tokenizer.from_file(str(path / "tokenizer.json"))
        self.eos = self.tok.token_to_id("<|content_model_end_sampling|>")
        if self.eos != 200006:
            raise ValueError("unexpected EOS")
        env = ImmutableSandboxedEnvironment(extensions=["jinja2.ext.loopcontrols"])

        def fail(msg):
            raise ValueError(msg)

        env.globals["raise_exception"] = fail
        env.filters["tojson"] = json.dumps
        self.template = env.from_string(
            _GENERATION_TAG_RE.sub("", (path / "chat_template.jinja").read_text())
        )

    def render(self, messages, generation):
        text = self.template.render(
            messages=messages, add_generation_prompt=generation, reasoning_effort="none"
        )
        return text, self.tok.encode(text, add_special_tokens=False).ids

    def encode(self, messages):
        if [m["role"] for m in messages] != ["user", "assistant"] or any(
            not m["content"].strip() or "<|" in m["content"] for m in messages
        ):
            raise ValueError("Invalid roles, empty message or control token")

        prompt, p = self.render(messages[:-1], True)
        full, f = self.render(messages, False)
        if not p or not full.startswith(prompt) or f[: len(p)] != p:
            raise ValueError("template prefix drift")
        if (
            len(f) > 8192
            or len(f) <= len(p)
            or f[-1] != self.eos
            or f.count(self.eos) != 1
        ):
            raise ValueError("invalid response/EOS or over 8192 tokens")
        return Encoded(tuple(f), len(p))


def batches(items, max_size, size, seed=42):
    # A preference item is one family, packed at the larger cost of the two arms.
    shuffled = list(items)
    random.Random(seed).shuffle(shuffled)
    batch = []
    tokens = 0
    for item in shuffled:
        n = size(item)
        if not 0 < n <= 32000:
            raise ValueError("item outside token budget")
        if batch and (len(batch) >= max_size or tokens + n > 32000):
            yield batch
            batch = []
            tokens = 0
        batch.append(item)
        tokens += n
    if batch:
        yield batch


def cosine_lr(
    step: int, total_steps: int, lr_max: float, lr_min: float, warmup_steps: int
) -> float:
    if step <= warmup_steps and warmup_steps > 0:
        return lr_max * (step / warmup_steps)
    progress = (step - warmup_steps) / max(1, total_steps - warmup_steps)
    progress = min(1.0, max(0.0, progress))
    return lr_min + 0.5 * (lr_max - lr_min) * (1.0 + math.cos(math.pi * progress))
