"""Answer a JSON map of prompts with a cached Qwen3 4B in MLX. Run with an environment that has mlx_lm."""

import json
import sys
from pathlib import Path

from mlx_lm import generate, load
from mlx_lm.sample_utils import make_sampler

job, out = Path(sys.argv[1]), Path(sys.argv[2])
model, tok = load("mlx-community/Qwen3-4B-Instruct-2507-4bit")
for name, prompt in json.loads(job.read_text()).items():
    ids = tok.apply_chat_template([dict(role="user", content=prompt)], add_generation_prompt=True)
    text = generate(model, tok, prompt=ids, max_tokens=900, sampler=make_sampler(temp=0.7, top_p=0.95))
    (out / f"qwen-{name}.txt").write_text(text.strip())
