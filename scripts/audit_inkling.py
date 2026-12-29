"""Reconstruct the first run offline. Print only aggregates, never sample text or run IDs."""

import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from itertools import takewhile
from pathlib import Path
from statistics import median

from compare_generators import edit_fraction, tokens
from export_original30 import prepare
from talklikeahuman.core import REWRITE, digest, read
from talklikeahuman.data import instruction
from talklikeahuman.eval import original30
from talklikeahuman.train.codec import Codec, cosine_lr
from talklikeahuman.train.plan import ROOT, load

RUN = Path("runs/inkling-original30-v1")


def describe(pairs):
    edits, prefixes, lengths, coverage = [], [], [], []
    for src, tgt in pairs:
        a, b = tokens(src), tokens(tgt)
        edits.append(edit_fraction(src, tgt))
        lengths.append(len(b) / len(a))
        prefixes.append(sum(1 for _ in takewhile(lambda ab: ab[0] == ab[1], zip(a, b))))
        triples = set(zip(a, a[1:], a[2:]))
        coverage.append(sum(t in triples for t in zip(b, b[1:], b[2:])) / (len(b) - 2))
    return {
        "n": len(edits),
        "median_word_edit": round(median(edits), 5),
        "min_word_edit": round(min(edits), 5),
        "max_word_edit": round(max(edits), 5),
        "edits_under_5pct": sum(x < 0.05 for x in edits),
        "median_matching_prefix_words": median(prefixes),
        "same_first_10_words": sum(p >= 10 for p in prefixes),
        "median_output_input_word_ratio": round(median(lengths), 5),
        "median_output_trigram_fraction_in_input": round(median(coverage), 5),
    }


def pairs(rows):
    for row in rows:
        prompt, target = row["messages"]
        src = prompt["content"].removeprefix(REWRITE + "\n\n")
        assert instruction(src) == [prompt] and target["role"] == "assistant"
        yield src, target["content"]


def training_labels(ids):
    rows = []
    for file in sorted(Path("reports/pangram").glob("web-*.csv")):
        with file.open() as f:
            rows.extend(r for r in csv.DictReader(f) if r["family"] in ids)
    assert Counter(r["family"] for r in rows) == Counter(ids)
    return {
        "dashboard": dict(Counter(r["draft_dashboard"] for r in rows)),
        "ai_100pct": sum(r["draft_ai_pct"] == "100" for r in rows),
        "ai_0pct": sum(r["draft_ai_pct"] == "0" for r in rows),
    }


def lamp(path):
    raw = path.read_bytes()
    # This exact published snapshot lacks one comma between span annotations.
    # Verify both paragraph fields independently against the untouched file.
    sha = hashlib.sha256(raw).hexdigest()
    assert sha == "9f9cfc19056f86d6842243bb9f20687c705dfa575106cf366ee9ab9bd9b4c7dc"
    text = raw.decode("utf8")
    fixed, changes = re.subn(r"}(\s*\n\s*){", r"},\1{", text)
    assert changes == 1
    rows = json.loads(fixed)
    assert len(rows) == 1057
    for key in ("preedit", "postedit"):
        values = re.findall(rf'^        "{key}": (.*),$', text, re.MULTILINE)
        assert [json.loads(v) for v in values] == [r[key] for r in rows]
    return {
        "sha256": sha,
        "all": describe((r["preedit"], r["postedit"]) for r in rows),
        "excluding_literary_fiction": describe(
            (r["preedit"], r["postedit"])
            for r in rows
            if r["type"] != "Literary Fiction"
        ),
    }


def audit():
    import fireworks.training.sdk as sdk

    plan = load(pangram=True)
    events = read(RUN / "events.jsonl")
    assert plan.report == json.loads((RUN / "plan.json").read_text())
    assert events[0]["plan"] == digest(plan.report)
    steps = [e for e in events if e["event"] == "sft"]
    for i, (event, batch) in enumerate(zip(steps, plan.sft, strict=True), 1):
        assert event["step"] == i
        assert event["lr"] == cosine_lr(i, len(steps), 1e-4, 1e-5, 1)
        assert event["response_tokens"] == sum(seq.response for seq in batch)
    for batch in plan.sft + plan.validation:
        for seq in batch:
            datum = seq.datum(sdk)
            inputs = datum.loss_fn_inputs
            assert inputs["target_tokens"].to_numpy().tolist() == list(seq.ids[1:])
            assert inputs["weights"].to_numpy().tolist() == (
                [0] * (seq.prompt - 1) + [1] * seq.response
            )
    config = json.loads((RUN / "generation.json").read_text())
    assert [e["path"] for e in events if e["event"] == "snapshot"] == [config["model"]]
    test = original30()
    preds = read(RUN / "predictions.jsonl")
    report = json.loads(Path("reports/original30/summary.json").read_text())
    assert (digest(test), digest(preds)) == (report["inputs"], report["predictions"])
    _, audits = prepare(test, preds, config)
    assert all(a["status"] == "ok" for a in audits)
    codec = Codec()
    outputs = []
    for row, pred in zip(test, preds, strict=True):
        src, tgt = row["draft"], pred["text"]
        enc = codec.encode(instruction(src) + [dict(role="assistant", content=tgt)])
        assert (enc.prompt, enc.response) == (pred["tokens_in"], pred["tokens_out"])
        outputs.append((src, tgt))
    train = read("data/pangram/sft.jsonl")
    assert digest(train) == plan.report["pangram_sft_digest"]
    dev = set(plan.report["sft_dev"])
    val = [r for r in read(ROOT / "sft.jsonl") if r["family"] in dev]
    assert len(val) == len(dev) == 20
    generators = Counter(
        r["selection"]["generator"]
        for r in read(ROOT / "decisions.jsonl")
        if r["family"] in dev
    )
    return {
        "train_labels": training_labels({r["family"] for r in train}),
        "train_targets": describe(pairs(train)),
        "validation_targets": describe(pairs(val)),
        "validation_draft_generators": dict(sorted(generators.items())),
        "test_outputs": describe(outputs),
        "changed_test_outputs": describe((a, b) for a, b in outputs if a != b),
    }


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions must be enabled for the audit")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--lamp", type=Path, help="Also compare the published LAMP snapshot"
    )
    parser.add_argument("--lamp-only", action="store_true", help="Skip the private run")
    args = parser.parse_args()
    if args.lamp_only and not args.lamp:
        parser.error("--lamp-only requires --lamp")
    result = {} if args.lamp_only else audit()
    if args.lamp:
        result["lamp"] = lamp(args.lamp)
    print(json.dumps(result, indent=2))
