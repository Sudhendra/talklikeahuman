"""Offline, reproducible Inkling data preflight. No provider imports."""

from collections import Counter, defaultdict
from dataclasses import dataclass
import json
from pathlib import Path
import re
from ..core import digest, read, REWRITE
from ..data import validate, instruction
from .codec import Codec, batches, CACHE, REV

ROOT = Path("data/scale/training")
MANIFEST = Path("reports/scale/full/training.json")


@dataclass
class Plan:
    sft: list
    validation: list
    paired: list
    probes: list
    binding: list
    report: dict


def bow(text):
    return Counter(re.findall(r"\w+", text.casefold()))


def overlap_vote(row):
    prompt = bow(row["prompt"][0]["content"].removeprefix(REWRITE + "\n\n"))

    def overlap(name):
        return sum((prompt & bow(row[name])).values())

    return (
        "win"
        if overlap("chosen") > overlap("rejected")
        else "loss"
        if overlap("chosen") < overlap("rejected")
        else "tie"
    )


def reserve(ids, meta):
    buckets = defaultdict(list)
    for fid in ids:
        buckets[meta[fid]["domain"]].append(fid)
    if len(buckets) != 10 or min(map(len, buckets.values())) < 3:
        raise ValueError("need training and validation in every domain")
    return {
        fid
        for group in buckets.values()
        for fid in sorted(group, key=lambda f: digest(["dev-v1", f]))[:2]
    }


def pref(row, codec):
    pair = tuple(
        codec.encode(row["prompt"] + [dict(role="assistant", content=row[k])])
        for k in ("chosen", "rejected")
    )
    if pair[0].ids == pair[1].ids:
        raise ValueError("token-identical alternatives")
    return pair


def pack(families):
    def cost(item):
        return max(sum(len(x.ids) for x in arm) for arm in item)

    return list(batches(families, 4, cost))


def binding_rows():
    out = []
    for x in read("benchmarks/binding.jsonl"):
        if bow(x["a"]) != bow(x["b"]) or bow(x["x"]) != bow(x["y"]):
            raise ValueError("word frequency leak")
        for prompt, yes, no in [("x", "a", "b"), ("y", "b", "a")]:
            out.append(
                dict(
                    family=x["id"],
                    prompt=instruction(x[prompt]),
                    chosen=x[yes],
                    rejected=x[no],
                )
            )
    return out


def load(path=CACHE):
    codec = Codec(path)
    files = json.loads(MANIFEST.read_text())["files"]

    def checked(name):
        rows = read(ROOT / name)
        if files[name]["digest"] != digest(rows):
            raise ValueError("changed data: " + name)
        return rows

    s, c, r, decisions = map(
        checked,
        ("sft.jsonl", "control.dpo.jsonl", "reversal.dpo.jsonl", "decisions.jsonl"),
    )
    validate(s, c, r)
    meta = {x["family"]: x for x in decisions}
    sv = reserve([x["family"] for x in s], meta)
    dv = reserve([x["family"] for x in r[::2]], meta)
    train, val, twins, probes = [], [], [], []
    for x in s:
        (val if x["family"] in sv else train).append(codec.encode(x["messages"]))
    for i in range(0, len(c), 2):
        fid = c[i]["family"]
        if c[i + 1]["family"] != fid:
            raise ValueError("non-adjacent twins")
        arms = tuple(pref(rows[i], codec) + pref(rows[i + 1], codec) for rows in (c, r))
        (probes if fid in dv else twins).append(arms)
    sft = list(batches(train, 16, lambda x: len(x.ids)))
    held = list(batches(val, 16, lambda x: len(x.ids)))
    paired = pack(twins)

    def sizes(xs):
        return dict(
            sequences=len(xs),
            assistant_tokens=sum(x.response for x in xs),
            tokens=sum(len(x.ids) for x in xs),
            max_length=max(len(x.ids) for x in xs),
        )

    ct, rt = [sizes([x for f in twins for x in f[a]]) for a in range(2)]
    if abs(ct["tokens"] / rt["tokens"] - 1) > 0.05:
        raise ValueError("arm imbalance")
    binding = binding_rows()
    tests = [pref(x, codec) for x in binding]
    report = dict(
        binding_hash=digest(binding),
        revision=REV,
        manifest=digest(files),
        sft=sizes(train),
        validation=sizes(val),
        control=ct,
        reversal=rt,
        sft_steps=len(sft),
        dpo_steps=len(paired),
        sft_dev=sorted(sv),
        preference_dev=sorted(dv),
        overlap_baseline={
            k: dict(Counter(overlap_vote(x) for x in rows))
            for k, rows in [
                ("binding", binding),
                ("control", c),
                ("reversal", r),
                ("reversal_dev", [x for x in r if x["family"] in dv]),
            ]
        },
        sft_generator=dict(
            Counter(
                meta[x["family"]]["selection"]["generator"]
                for x in s
                if x["family"] not in sv
            )
        ),
        changed_axes=dict(Counter(x["axis"] for x in r[::2] if x["family"] not in dv)),
        sft_drafts_with_fewer_words=sum(
            len(x["messages"][0]["content"].split("\n\n", 1)[1].split())
            < len(x["messages"][1]["content"].split())
            for x in s
        ),
        sft_sources_with_question_context_flags=sum(
            bool(
                re.search(
                    r"\b(other answers?|your question|as mentioned above|your post|as you (say|mention)|original poster)\b",
                    x["messages"][1]["content"],
                    re.I,
                )
            )
            for x in s
        ),
    )
    return Plan(
        sft,
        held,
        paired,
        pack(probes),
        [sum(tests[j : j + 8], ()) for j in range(0, len(tests), 8)],
        report,
    )


if __name__ == "__main__":
    print(json.dumps(load().report, indent=2))
