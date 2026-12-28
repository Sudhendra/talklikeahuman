"""Prepare masked review packets and aggregate the fixed 25-family pilot offline."""

import argparse
import csv
import json
import random
import re
import statistics
from collections import Counter
from pathlib import Path

from talklikeahuman.core import digest, draft_prompt, read, save, sources
from talklikeahuman.data import clean
from talklikeahuman.eval import norm

RUN = Path("runs/compare")
OUT = Path("reports/generators")
MODELS = ("llama", "gemini", "codex")
JUDGES = ("gemini", "codex")
SOURCES = sources("pilot/sources.tsv")
RUBRIC = """You are reviewing draft-generation data. Do not use tools, access files or execute commands.
The 25 numbered groups contain one reference and three anonymized draft paraphrases each, in random order.
Evaluate EACH of the 75 drafts independently against its reference. Do not rank them. All three may pass or fail.
For each draft return one grade:
P = no material change of meaning. Synonyms, formal tone, spelling out numbers, different sentence structures, contraction changes or similar phrasing are fine.
F = any omitted, added, contradicted or materially changed detail. Check who did what, amount, timing, degree of certainty, conditions, humor or opinion, causal claims. Do not invent context to excuse errors.
G = faithful but grammatically broken, incoherent, or containing extra assistant commentary. Stiff style alone is intentional.
Grade the content as written, even when the reference seems odd. Do not penalize identical wording here. For F or G include the specific defect in at most eight words.
Output exactly one valid JSON object. Keys are the provided group IDs. Each value is an array of three strings in the same order as that group's drafts. Each string must be "P", "F specific defect", or "G specific defect". No markdown.
"""


def strict_json(path):
    def unique(pairs):
        d = dict(pairs)
        if len(d) != len(pairs):
            raise ValueError(f"duplicate key in {path}")
        return d

    text = Path(path).read_text().strip()
    text = re.sub(r"^\x60{3}(?:json)?\s*|\s*\x60{3}$", "", text)
    return json.loads(text, object_pairs_hook=unique)


def prepare(v):
    raw = {m: strict_json(RUN / f"{m}{v}.json") for m in JUDGES}
    llama = read("pilot/drafts.jsonl") + read("pilot/light.jsonl")
    raw["llama"] = {x["id"]: x["text"] for x in llama if x["variant"] == v}
    expected = {r["id"] for r in SOURCES}
    if any(set(batch) != expected for batch in raw.values()):
        raise ValueError("missing IDs")
    records = []
    for r in SOURCES:
        for m in MODELS:
            text = raw[m][r["id"]]
            if not isinstance(text, str) or not text.strip():
                raise ValueError("empty output")
            records.append(
                dict(
                    source=r["id"],
                    variant=v,
                    model=m,
                    text=text,
                    prompt_hash=digest(draft_prompt(r, v)),
                    source_hash=digest(r),
                )
            )
    save(OUT / f"outputs-{v}.jsonl", records)
    for judge in JUDGES:
        _, prompt = packet(records, judge, v)
        (RUN / f"judge-{judge}{v}.txt").write_text(prompt)


def packet(records, judge, v):
    rng = random.Random(f"tlah:01:{judge}:{v}")
    refs = SOURCES.copy()
    rng.shuffle(refs)
    index = {(x["source"], x["model"]): x for x in records}
    key = {}
    batch = {}
    for i, r in enumerate(refs):
        tag = f"x{i + 1:02d}"
        choices = [index[r["id"], m] for m in MODELS]
        rng.shuffle(choices)
        key[tag] = choices
        batch[tag] = dict(
            reference=r["reference"], drafts=[clean(x["text"]) for x in choices]
        )
    return key, RUBRIC + json.dumps(batch, ensure_ascii=False)


def collect(v):
    records = read(OUT / f"outputs-{v}.jsonl")
    answers = {}
    for judge in JUDGES:
        key, prompt = packet(records, judge, v)
        if (RUN / f"judge-{judge}{v}.txt").read_text() != prompt:
            raise ValueError("prompt drift")
        result = strict_json(RUN / f"grade-{judge}{v}.json")
        if set(result) != set(key):
            raise ValueError(f"{judge} IDs differ")
        for tag, choices in key.items():
            for r, grade in zip(choices, result[tag], strict=True):
                if grade != "P" and not re.fullmatch("[FG] .+", grade):
                    raise ValueError(grade)
                answers.setdefault(digest(r), {})[judge] = grade
    save(
        OUT / f"grades-{v}.jsonl",
        [dict(row_hash=digest(x), **answers[digest(x)]) for x in records],
    )


def tokens(text):
    return re.findall(r"\w+(?:'\w+)?", norm(text).replace("’", "'"))


def edit_fraction(source, draft):
    a, b = tokens(source), tokens(draft)
    cost = list(range(len(b) + 1))
    for i, w in enumerate(a, 1):
        nxt = [i]
        for j, t in enumerate(b, 1):
            nxt.append(min(cost[j] + 1, nxt[-1] + 1, cost[j - 1] + (w != t)))
        cost = nxt
    return cost[-1] / max(1, len(a), len(b))


def measure(records, grades):
    source = {s["id"]: s for s in SOURCES}
    measured = []
    for x, g in zip(records, grades, strict=True):
        r = source[x["source"]]
        if (
            digest(x) != g["row_hash"]
            or digest(r) != x["source_hash"]
            or digest(draft_prompt(r, x["variant"])) != x["prompt_hash"]
        ):
            raise ValueError("content changed after grading")
        draft = clean(x["text"])
        ref = r["reference"]
        anchor = draft.count(r["old"]) == 1 and r["new"] not in draft
        ratio = len(draft.split()) / len(ref.split())
        passes = [g[j] == "P" for j in JUDGES]
        edit = edit_fraction(ref, draft)
        screened = all(passes) and anchor and 0.70 <= ratio <= 1.30
        measured.append(
            dict(
                **x,
                **g,
                both=all(passes),
                disagree=sum(passes) == 1,
                edited=edit,
                ratio=ratio,
                anchor=anchor,
                screened=screened,
                usable=screened and edit >= 0.1,
            )
        )
    return measured


def stats(rows):
    counts = Counter(r["source"] for r in rows if r["usable"])
    return dict(
        n=len(rows),
        both=sum(r["both"] for r in rows),
        **{j + "_pass": sum(r[j] == "P" for r in rows) for j in JUDGES},
        disagreement=sum(r["disagree"] for r in rows),
        exact_anchor=sum(r["anchor"] for r in rows),
        length_ratio=round(statistics.mean(r["ratio"] for r in rows), 3),
        median_edit=round(statistics.median(r["edited"] for r in rows), 3),
        copy=sum(r["edited"] == 0 for r in rows),
        usable=sum(counts.values()),
        unique_usable=len(
            {(r["source"], norm(clean(r["text"]))) for r in rows if r["usable"]}
        ),
        sources=len(counts),
        two_distinct=sum(
            len(
                {
                    norm(clean(x["text"]))
                    for x in rows
                    if x["source"] == s and x["usable"]
                }
            )
            >= 2
            for s in counts
        ),
        threshold_sensitivity={
            str(t): sum(r["screened"] and r["edited"] >= t for r in rows)
            for t in [0.05, 0.1, 0.15, 0.20]
        },
    )


def delta(rows, a, b, field):
    diffs = []
    for s in SOURCES:
        group = [r for r in rows if r["source"] == s["id"]]
        diffs.append(
            statistics.mean(r[field] for r in group if r["model"] == a)
            - statistics.mean(r[field] for r in group if r["model"] == b)
        )
    rng = random.Random(42)
    draws = sorted(
        sum(rng.choices(diffs, k=len(diffs))) / len(diffs) for _ in range(10000)
    )
    return [
        round(100 * x, 2) for x in (draws[249], statistics.mean(diffs), draws[9749])
    ]


def summarize():
    rows = []
    for v in range(4):
        group = measure(
            read(OUT / f"outputs-{v}.jsonl"), read(OUT / f"grades-{v}.jsonl")
        )
        if Counter((x["source"], x["model"], x["variant"]) for x in group) != Counter(
            (s["id"], m, v) for s in SOURCES for m in MODELS
        ):
            raise ValueError("incomplete comparison")
        rows.extend(group)
    result = {}
    for m in MODELS:
        selected = [r for r in rows if r["model"] == m]
        result[m] = dict(
            overall=stats(selected),
            prompts=[
                stats([x for x in selected if x["variant"] == v]) for v in range(4)
            ],
        )
    result["codex_minus_gemini_pp"] = {
        f: delta(rows, "codex", "gemini", f) for f in ("both", "usable")
    }
    payload = json.dumps(
        dict(refs=SOURCES, results=result, rows=rows), ensure_ascii=False
    )
    template = Path(__file__).with_name("comparison.html").read_text()
    (OUT / "index.html").write_text(
        template.replace("__DATA__", payload.replace("<", "\\u003c"))
    )
    (OUT / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
    save(OUT / "eligible.jsonl", [r for r in rows if r["usable"]])

    with (OUT / "audit.csv").open("w", encoding="utf8", newline="") as f:
        fields = [
            "source",
            "variant",
            "model",
            "reference",
            "text",
            "gemini",
            "codex",
            "both",
            "anchor",
            "ratio",
            "edited",
            "usable",
        ]
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        refs = {r["id"]: r["reference"] for r in SOURCES}
        for x in rows:
            writer.writerow(dict(**x, reference=refs[x["source"]]))
    # Post-hoc shortlist. Keep failed or duplicated pairs out, even on a later rerun.
    candidate = {
        (x["source"], x["model"], x["variant"]): x["text"] for x in rows if x["usable"]
    }
    shortlist = []
    for s in SOURCES:
        sid = s["id"]
        first = candidate.get((sid, "codex", 1))
        second = candidate.get((sid, "gemini", 2))
        if first and second and tokens(first) != tokens(second):
            shortlist.append(
                dict(
                    source=sid,
                    reference=s["reference"],
                    codex_wordy=first,
                    gemini_light=second,
                )
            )
    save(OUT / "paired-shortlist.jsonl", shortlist)
    for m in MODELS:
        print(m, result[m]["overall"])
        print(
            [(p["both"], p["usable"], p["median_edit"]) for p in result[m]["prompts"]]
        )
    print(result["codex_minus_gemini_pp"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "stage",
        choices=("prepare", "collect", "summarize"),
        default="summarize",
        nargs="?",
    )
    parser.add_argument("variants", type=int, nargs="*")
    args = parser.parse_args()
    if args.stage == "summarize":
        summarize()
    else:
        for v in args.variants or range(4):
            (prepare if args.stage == "prepare" else collect)(v)
