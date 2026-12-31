"""Runs on the rented GPU: one rewrite per draft from each rival, with its maker's own prompt and settings."""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

SEED = 20261231
ECO = (
    "Rewrite the following draft so it reads like natural human writing in the same language, voice, register, and point of view. "
    "Keep the same paragraph structure and every numbered or bulleted item, and preserve every fact, proper name, number, date, "
    "direct quote, URL, placeholder, memo or section header, required safeguard, and hedge verbatim. "
    "Do not omit any point or invent any new details, outside knowledge, or claims, and keep the length close to the original. "
    "Output only the rewrite."
)
SMAUG = (
    "Rewrite the AI-written text below so that it reads as if a person wrote it, in a person's own voice, wording and rhythm.\n\n"
    "Keep every fact, number, name and quote. Keep the structure and the language of the text. Output only the rewritten text.\n\n"
    "Text:\n{text}"
)
TEXT_ONLY = dict(dtype="bfloat16", max_model_len=8192, gpu_memory_utilization=0.9, limit_mm_per_prompt=dict(image=0, audio=0, video=0))
# Prompts and settings come from each model card, read December 30, 2026. EcoHuman-1 is by EcoGPT, https://ecogpt.com.
RIVALS = {
    "ecohuman-1": dict(
        repo="ecogpt/humanizer-v195b-nvfp4",
        revision="2412d7385d7446564f9671d90bcdcf529da41844",
        engine=dict(max_model_len=4096, max_num_seqs=8, gpu_memory_utilization=0.95),
        sampling=dict(temperature=1.02, top_p=0.96, min_p=0.02, presence_penalty=0.09, stop=["[INST]", "</s>"]),
    ),
    "humanizer-12b": dict(
        repo="jialinyyzz/humanizer",
        revision="2e57b6528a4070c33f3e09ca24e3325a84272f68",
        engine=TEXT_ONLY,
        sampling=dict(temperature=1.0, top_p=0.95, top_k=-1, min_p=0.0, repetition_penalty=1.0),
    ),
    "smaug-12b": dict(
        repo="abacusai/Smaug-Humanizer",
        revision="02666472dbbe7bf1d9ed0abbf684f640e0346f06",
        engine=TEXT_ONLY,
        sampling=dict(temperature=1.0, top_p=0.95, top_k=64, stop=["<end_of_turn>"]),
    ),
}


def prompt(name, draft, form=None):
    """What the model reads. Smaug's goes through its chat template afterwards."""
    draft = draft.strip()
    if name == "ecohuman-1":
        return f"[INST] {ECO}\n\n{draft}[/INST] "
    if name == "smaug-12b":
        return SMAUG.format(text=draft)
    return form["instr"] + "\n\n" + draft + form["sep"]


def room(name, draft):
    return min(2048, max(380, int(len(draft.split()) * 2.5) + 220)) if name == "ecohuman-1" else 2048


def fetch(name):
    from huggingface_hub import snapshot_download

    r = RIVALS[name]
    return snapshot_download(r["repo"], revision=r["revision"], allow_patterns=["*.json", "*.jinja", "*.safetensors", "*.model"], max_workers=16)


def rewrite(name, drafts, out):
    from vllm import LLM, SamplingParams

    r, folder = RIVALS[name], fetch(name)
    form = json.loads((Path(folder) / "prompt_format.json").read_text()) if name == "humanizer-12b" else None
    if form and not hashlib.sha256(prompt(name, "X", form).encode()).hexdigest().startswith("cc51d66b4c593fbe"):
        raise SystemExit("The prompt does not match the check value on the model card")
    llm = LLM(model=folder, seed=SEED, generation_config="vllm", **r["engine"])
    asks = [prompt(name, d["draft"], form) for d in drafts]
    how = [SamplingParams(**r["sampling"], max_tokens=room(name, d["draft"]), seed=SEED + i) for i, d in enumerate(drafts)]
    got = llm.chat([[dict(role="user", content=a)] for a in asks], how) if name == "smaug-12b" else llm.generate(asks, how)
    rows = []
    for d, g in zip(drafts, got, strict=True):
        o = g.outputs[0]
        text = o.text.strip()
        rows.append(dict(id=d["id"], condition=name, text=text, status="ok" if text and o.finish_reason == "stop" else "failed", finish=o.finish_reason))
    out.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--only", choices=RIVALS)
    p.add_argument("--fetch", action="store_true")
    args = p.parse_args()
    here = Path(__file__).parent
    if args.only:
        if args.fetch:
            return fetch(args.only)
        drafts = [json.loads(x) for x in (here / "drafts.jsonl").read_text().splitlines()]
        return rewrite(args.only, drafts, here / f"{args.only}.jsonl")
    # The small models download while the large one works. Each model gets its own process, so its memory is freed.
    ahead = [subprocess.Popen([sys.executable, __file__, "--only", n, "--fetch"]) for n in list(RIVALS)[1:]]
    codes = {}
    for i, n in enumerate(RIVALS):
        if i:
            ahead[i - 1].wait()
        codes[n] = subprocess.run([sys.executable, __file__, "--only", n]).returncode
    (here / "done.json").write_text(json.dumps(codes))


if __name__ == "__main__":
    main()
