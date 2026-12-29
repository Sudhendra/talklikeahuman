"""Rank stage 1 samples with the local probe and write blind review batches."""

import argparse
import os
import json
import random
from collections import defaultdict
from pathlib import Path

import numpy as np

from talklikeahuman.core import digest, read, save

os.environ.setdefault("TQDM_DISABLE", "1")
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
SIGNAL = Path("runs/signal")
LAYER = 11  # TinyLlama middle layer used in scripts/signal/control.py


def probe():
    """The multi-genre probe from the signal study: forum answers, their AI edits, Dolly and Wikipedia."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import GroupKFold
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    rows = json.loads((SIGNAL / "rows.json").read_text())
    states, control = np.load(SIGNAL / "tiny.npy")[:, 1], np.load(SIGNAL / "ctrl.npy")
    keep = [i for i, r in enumerate(rows) if r["kind"] in ("human_forum", "llm_edit_codex")]
    x = np.r_[states[keep], control]
    y = np.r_[[rows[i]["kind"] == "llm_edit_codex" for i in keep], np.zeros(len(control))].astype(int)
    groups = [rows[i]["fam"] for i in keep] + [f"c{i}" for i in range(len(control))]

    def fit(a, b):
        return make_pipeline(StandardScaler(), LogisticRegression(C=0.003, max_iter=2000)).fit(a, b)

    held = np.zeros(len(y))
    for a, b in GroupKFold(5).split(x, y, groups):
        held[b] = fit(x[a], y[a]).decision_function(x[b])
    return fit(x, y), float(np.percentile(held[y == 0], 95))


def embed(texts):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    name = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
    tok = AutoTokenizer.from_pretrained(name, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(name, dtype=torch.float16, local_files_only=True).to("mps").eval()
    out = []
    with torch.no_grad():
        for text in texts:
            ids = tok(text, return_tensors="pt").input_ids[:, :1024].to("mps")
            out.append(model(ids, output_hidden_states=True).hidden_states[LAYER][0].float().mean(0).cpu().numpy())
    return np.stack(out)


def packet(rows, drafts, size=6):
    """Batches follow probe order but the order inside a batch is shuffled and unlabeled."""
    groups = defaultdict(list)
    for r in rows:
        if r["condition"] != "final-hot" or r["status"] != "ok":
            continue
        if 0.8 <= len(r["text"].split()) / len(drafts[r["id"]].split()) <= 1.3:
            groups[r["id"]].append(r)
    batches, key = [], {}
    for name, items in sorted(groups.items()):
        items.sort(key=lambda r: r["score"])
        for i in range(0, len(items), size):
            part = items[i : i + size]
            random.Random(digest([name, i])).shuffle(part)
            entry = dict(draft=name, batch=i // size + 1, original=drafts[name], candidates={})
            for j, r in enumerate(part):
                code = f"{name}-{i // size + 1}{chr(97 + j)}"
                entry["candidates"][code] = r["text"]
                key[code] = {k: r[k] for k in ("id", "seed", "step", "score")}
            batches.append(entry)
    return batches, key


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("run", type=Path)
    p.add_argument("--held", type=int, default=128, help="held-out pairs used to check the probe")
    args = p.parse_args()
    from sklearn.metrics import roc_auc_score

    model, line = probe()
    rows = read(args.run / "samples.jsonl") if (args.run / "samples.jsonl").exists() else []
    held = [r for r in read("data/hip/sft.jsonl") if r["split"] == "validation"][: args.held]
    drafts = {f"a0{i}": Path(f"runs/astra4/texts/a0{i}-draft.txt").read_text().strip() for i in range(1, 5)}
    good = [r for r in rows if r["status"] == "ok"]
    texts = [r["ai"] for r in held] + [r["human"] for r in held] + list(drafts.values()) + [r["text"] for r in good]
    z = model.decision_function(embed(texts)) - line  # above zero means flagged as AI
    n = len(held)
    ai, human, own = z[:n], z[n : 2 * n], z[2 * n : 2 * n + 4]
    if n:
        print(f"held-out pairs: AUC {roc_auc_score([1] * n + [0] * n, z[: 2 * n]):.3f}, flagged AI {(ai > 0).mean():.2f}, human {(human > 0).mean():.2f}")
    print("drafts", dict(zip(drafts, own.round(2).tolist())))
    groups = defaultdict(list)
    for r, s in zip(good, z[2 * n + 4 :]):
        r["score"] = float(s)
        groups[r["condition"], r["step"]].append(s)
    for k, v in groups.items():
        print(*k, f"n={len(v)} flagged {np.mean(np.array(v) > 0):.2f} median {np.median(v):.2f}")
    if good:
        save(args.run / "scored.jsonl", good)
        batches, key = packet(good, drafts)
        save(args.run / "review.jsonl", batches)
        (args.run / "review-key.json").write_text(json.dumps(key, indent=2))
        print("review batches", len(batches), "candidates", len(key))


if __name__ == "__main__":
    main()
