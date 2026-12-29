"""Why stage 1 plateaus: outcome independence, training-pair noise and the held-out accent test. Local only."""

import json
import re
from collections import Counter
from pathlib import Path

import numpy as np

from talklikeahuman.core import read

RATE = Path("runs/hip2/rate")
QUANT = {"most", "many", "some", "few", "several", "all", "every", "always", "never", "often", "usually", "only"}
STRONG = {"most", "all", "every", "always", "never", "only"}
MODAL = {"may", "might", "could", "can", "will", "must", "should", "would"}


def words(text):
    return re.findall(r"[a-z0-9']+", text.lower())


def sentences(text):
    return len([s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if len(s.split()) > 2])


def copied(new, old, n=4):
    a, b = words(new), words(old)
    seen = {tuple(b[i : i + n]) for i in range(len(b) - n + 1)}
    return float(np.mean([tuple(a[i : i + n]) in seen for i in range(len(a) - n + 1)]))


def outcomes():
    key = json.loads((RATE / "key.json").read_text())
    pangram = json.loads((RATE / "pangram.json").read_text())
    faithful = set(json.loads((RATE / "verdicts.json").read_text())["faithful"])
    for d in ("a01", "a02", "a03", "a04"):
        draft = Path(f"runs/astra4/texts/{d}-draft.txt").read_text()
        mine = [c for c in key if key[c]["id"] == d]
        print(
            d,
            "human", sum(pangram[c]["human"] == 100 for c in mine),
            "faithful", sum(c in faithful for c in mine),
            "of", len(mine),
            "| 4-word copy %.2f" % np.mean([copied(key[c]["text"], draft) for c in mine]),
            "| sentences %.1f vs draft %d" % (np.mean([sentences(key[c]["text"]) for c in mine]), sentences(draft)),
        )
    good = [c for c in key if key[c]["id"] in ("a01", "a03")]
    print("a01+a03 (human, faithful):", dict(Counter((pangram[c]["human"] == 100, c in faithful) for c in good)))


def pairs():
    train = [r for r in read("data/hip/sft.jsonl") if r["split"] == "train"]

    def added(group):
        return np.mean([bool((set(words(r["human"])) & group) - set(words(r["ai"]))) for r in train])

    print("targets with a quantifier the input lacks %.2f, strong %.2f, modal %.2f" % tuple(map(added, (QUANT, STRONG, MODAL))))
    print("sentence count within one: %.2f" % np.mean([abs(sentences(r["human"]) - sentences(r["ai"])) <= 1 for r in train]))
    you = [np.mean([w in ("you", "your", "you're") for w in words(r["human"])]) > 0.01 for r in train]
    print("addressed to a reader: %.2f of %d" % (np.mean(you), len(train)))


def accent():
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score
    from sklearn.model_selection import GroupKFold, cross_val_predict
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    from hip_rank import embed

    source = {r["id"]: r for r in read("data/hip/sft.jsonl")}
    samples = [r for r in read("runs/hip2/samples.jsonl") if r["condition"].startswith("held") and r["status"] == "ok"]
    ids = sorted({r["id"] for r in samples})
    sets = dict(paraphrase=[source[i]["ai"] for i in ids])
    for c in ("held-hot", "held-cool"):
        got = {r["id"]: r["text"] for r in samples if r["condition"] == c}
        sets[c] = [got[i] for i in ids]
    n = len(ids)
    human = embed([source[i]["human"] for i in ids])
    y, groups = np.r_[np.zeros(n), np.ones(n)], np.r_[np.arange(n), np.arange(n)]
    for name, texts in sets.items():
        model = make_pipeline(StandardScaler(), LogisticRegression(C=0.003, max_iter=2000))
        s = cross_val_predict(model, np.r_[human, embed(texts)], y, groups=groups, cv=GroupKFold(6), method="decision_function")
        print(f"human vs {name}: AUC {roc_auc_score(y, s):.2f}, n={n}")


if __name__ == "__main__":
    outcomes()
    pairs()
    accent()
