"""Does EcoSlop-9B by EcoGPT (https://ecogpt.com) agree with Pangram labels we already hold?

build and report run in the project's environment, scan in the one that has MLX (runs/ecoslop/venv).
"""

import argparse
import json
import random
import sys
from pathlib import Path

RUN = Path("runs/ecoslop")
COPY = Path.home() / ".cache/talklikeahuman/ecoslop-model"  # the same files outside iCloud, which empties the ones in the project
MODEL = COPY if COPY.exists() else RUN / "model"
TEXTS, SCORES, MAIN = RUN / "texts.jsonl", RUN / "scores.jsonl", "hard"
NEED = 0.75


def read(path):
    return [json.loads(line) for line in Path(path).open()]


def build():
    """Every rewrite Pangram has labelled, with its draft, so copying can be measured on the same rows."""
    from native_pairs import overlap

    drafts = {r["id"]: r["draft"] for f in ("hard", "train", "test2") for r in read(f"data/native/{f}/drafts.jsonl")}
    samples = {f"{r['id']}~{r['seed'] // 1000}": r["text"] for r in read("runs/native-hard/samples.jsonl")}
    rows = []

    def add(group, code, doc, text, label):
        rows.append(dict(code=f"{group}-{code}", group=group, id=doc, text=text, human=label == "Human", label=label, copied=overlap(text, drafts[doc])))

    key, labels = (json.load(open(f"runs/native-hard/{f}.json")) for f in ("key", "labels"))
    for c, v in key.items():
        if v[0] == "h":
            add(MAIN, c, v.split("~")[0], samples[v], labels[c])
    for group, folder, arms in (("three-pass", "native-train/eval", {"after"}), ("one-pass", "native-first/eval", {"epoch1"}), ("rivals", "race", {"ecohuman-1", "humanizer-12b", "smaug-12b"})):
        key, labels = (json.load(open(f"runs/{folder}/{f}.json")) for f in ("key", "labels"))
        for c in sorted(labels):
            if key[c]["arm"] in arms:
                add(group, c, key[c]["id"], key[c]["text"], labels[c])
    TEXTS.write_text("".join(json.dumps(r) + "\n" for r in rows))
    print({g: (sum(r["group"] == g for r in rows), sum(r["human"] for r in rows if r["group"] == g)) for g in dict.fromkeys(r["group"] for r in rows)})


def scan(texts=TEXTS, out_path=SCORES):
    """Resumes where it stopped. The maker's own loader and settings, one text at a time."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("ecoslop_mlx", MODEL / "ecoslop_mlx.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["ecoslop_mlx"] = mod
    spec.loader.exec_module(mod)
    mod.mx.set_cache_limit(256 * 2**20)  # Texts differ in length, and MLX otherwise keeps a buffer for each. That filled the memory.
    engine = mod.EcoSlopMLXEngine(MODEL)
    done = {r["code"] for r in read(out_path)} if out_path.exists() else set()
    with out_path.open("a") as out:
        for r in read(texts):
            if r["code"] not in done:
                got = engine.score_texts([r["text"]], batch_size=1)[0]
                out.write(json.dumps(dict(got, code=r["code"])) + "\n")
                out.flush()
                mod.mx.clear_cache()


def auc(pairs):
    a, b = [s for s, human in pairs if human], [s for s, human in pairs if not human]
    return sum((x > y) + 0.5 * (x == y) for x in a for y in b) / (len(a) * len(b)) if a and b else None


def spread(rows, names, turns=2000):
    """95% ranges for each signal's AUC and for the first minus the last, resampling whole drafts."""
    by = {}
    for r in rows:
        by.setdefault(r["id"], []).append(r)
    ids, rng, got = sorted(by), random.Random(1), []
    while len(got) < turns:
        pick = [r for i in rng.choices(ids, k=len(ids)) for r in by[i]]
        one = [auc([(r[n], r["human"]) for r in pick]) for n in names]
        if None not in one:
            got.append(one + [one[0] - one[-1]])
    return [tuple(round(sorted(c)[int(turns * q)], 3) for q in (0.025, 0.975)) for c in zip(*got)]


def report():
    scores = {r["code"]: r for r in read(SCORES)}
    rows = []
    for r in read(TEXTS):
        s = scores[r["code"]]
        rows.append(dict(r, pangram=s["pg41_logit"], gptzero=s["gz5_logit"], origin=s["p_origin_human"], fresh=-r["copied"], passes=s["passes_pg41"]))
    names, out = ("pangram", "gptzero", "origin", "fresh"), {}
    for g in dict.fromkeys(r["group"] for r in rows):
        part = [r for r in rows if r["group"] == g]
        top = sorted(part, key=lambda r: -r["pangram"])[: max(1, len(part) // 3)]
        kept = [r for r in part if r["passes"]]
        out[g] = dict(
            texts=len(part), human=sum(r["human"] for r in part), auc={n: round(auc([(r[n], r["human"]) for r in part]), 3) for n in names},
            top_third_human=f"{sum(r['human'] for r in top)}/{len(top)}", passed_by_ecoslop_human=f"{sum(r['human'] for r in kept)}/{len(kept)}",
        )
    main = [r for r in rows if r["group"] == MAIN]
    out["range on hard"] = dict(zip((*names, "pangram minus fresh"), spread(main, names)))
    out["pass"] = out[MAIN]["auc"]["pangram"] >= NEED
    (RUN / "result.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=["build", "scan", "report"])
    p.add_argument("--texts", type=Path, default=TEXTS)
    p.add_argument("--scores", type=Path, default=SCORES)
    args = p.parse_args()
    dict(build=build, scan=lambda: scan(args.texts, args.scores), report=report)[args.action]()
