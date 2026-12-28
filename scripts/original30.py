"""Collect one response per original brief. Never overwrite a frozen suite."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

from run_scale import MODELS, cached_result
from talklikeahuman.core import MODEL, REWRITE, digest, local, read, save
from talklikeahuman.data import audit_overlap

ROOT = Path("benchmarks/original30")
CACHE = Path("runs/original30")
BRIEFS_SHA256 = "4a5ae19d0c0b562e59451ed8c92e74600be3f8bd53bf85d2ec45fd7820fd4903"
SUFFIX = "Write 220 to 260 words in English, aiming for 240. Use paragraphs without a title, headings or lists. Return only the passage."
HEADER = """Answer each independent writing prompt once. Do not use tools, access files or execute commands. Return a single valid JSON object mapping each original ID to its passage as a string with escaped paragraph breaks. No markdown, no other keys or explanation.
"""


def briefs():
    path = ROOT / "briefs.tsv"
    if hashlib.sha256(path.read_bytes()).hexdigest() != BRIEFS_SHA256:
        raise ValueError("Prompts differ from the registered list")
    with path.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def generate(generator, execute=False):
    tasks = {
        r["id"]: r["brief"] + " " + SUFFIX
        for r in briefs()
        if r["generator"] == generator
    }
    if execute and (ROOT / "drafts.jsonl").exists():
        raise ValueError("Suite frozen")
    if generator != "llama":
        packet = HEADER + json.dumps(tasks, ensure_ascii=False)
        return cached_result("gen", generator, 0, tasks, packet, execute, CACHE)[1]
    outputs = {}
    for i, (key, prompt) in enumerate(tasks.items(), start=42):
        path = CACHE / f"{key}-{digest([MODEL, prompt, i])[:12]}.jsonl"
        if not path.exists() and execute:
            save(path, [local(prompt, i, limit=768)])
        (row,) = read(path)
        if (
            row["status"] != "ok"
            or row["prompt_hash"] != digest(prompt)
            or row["model"] != MODEL
            or row["seed"] != i
        ):
            raise ValueError(f"Incomplete or changed response for {key}")
        outputs[key] = row["text"]
    return outputs


def check_training(rows):
    training = read("data/pangram/sft.jsonl")
    expected = json.loads(Path("reports/pangram/training.json").read_text())
    if digest(training) != expected["train_digest"]:
        raise ValueError("Changed training corpus")
    groups = {r["id"]: [r["draft"]] for r in rows}
    if len(groups) != 30 or groups.keys() & {r["family"] for r in training}:
        raise ValueError("Missing, duplicated or reused test family")
    for item in training:
        draft, target = item["messages"]
        groups[item["family"]] = [
            draft["content"].removeprefix(REWRITE + "\n\n"),
            target["content"],
        ]
    audit_overlap(groups)
    return expected["train_digest"]


def freeze():
    target = ROOT / "drafts.jsonl"
    lock = ROOT / "manifest.json"
    if target.exists() or lock.exists():
        raise ValueError("Suite frozen")
    models = dict(MODELS, llama=MODEL)
    outputs = {m: generate(m) for m in models}
    rows = []
    for item in briefs():
        key, generator = item["id"], item["generator"]
        text = outputs[generator][key]
        rows.append(
            dict(
                id=key,
                family=key,
                genre=item["genre"],
                generator=generator,
                model=models[generator],
                draft=text,
            )
        )
    training = check_training(rows)
    llama_manifest = (
        Path.home() / ".ollama/models/manifests/registry.ollama.ai/library/llama3.2/3b"
    )
    llama_hash = hashlib.sha256(llama_manifest.read_bytes()).hexdigest()
    save(target, rows)
    manifest = dict(
        suite="original30-v1",
        count=len(rows),
        protocol_commit="9729f7f8c0194926f247ef0e14b6d3f9f3f401d1",
        training_digest=training,
        sha256={
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in [ROOT / "briefs.tsv", target]
        },
        words={r["id"]: len(r["draft"].split()) for r in rows},
        models=models,
        prompt_suffix=SUFFIX,
        batch_instruction=HEADER,
        llama=dict(
            temperature=0.45,
            first_seed=42,
            num_predict=768,
            manifest_sha256=llama_hash,
        ),
    )
    lock.write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=[*MODELS, "llama", "freeze", "audit"])
    args = parser.parse_args()
    if args.action == "freeze":
        freeze()
    elif args.action == "audit":
        from talklikeahuman.eval import original30

        print(check_training(original30()))
    else:
        for ident, text in generate(args.action, execute=True).items():
            print(ident, len(text.split()))
