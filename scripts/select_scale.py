"""Freeze a human-source pilot and an untouched reserve before any model calls."""

import hashlib
import json
import random
import re
from collections import defaultdict, Counter
from pathlib import Path
from talklikeahuman.core import digest, save, read, sources
from talklikeahuman.eval import prose, norm
from talklikeahuman.data import audit_overlap

ROOT = Path("data/scale")
SHARD = "966d8848226d50568f02ed970aea7082269b7b400a2e5d67d8c8cd771b4bbd26"
SITES = "workplace academia ux travel cooking photo softwareengineering worldbuilding bicycles rpg".split()
BOUNDS = [(200, 249), (250, 299), (300, 399), (400, 600)]
# Keep prose only. Omit contact details, long quotes, pasted code, and sensitive topics.
EXCLUDE = re.compile(
    r'https?://|www\.|[{}<>@\\$\[\]\x60]|\d{7,}|(?:\d[ -]){6}|\b(?:password|exploit|malware|hack(?:ing)?|cryptography|poison|genetic|virus|vaccine|kill|weapon|bomb|firearm|suicid\w*|porn\w*|sexual|assault|cancer|soldier|gun|patient|pregnan\w*|diagnos\w*|prescription|lawsuit|drugs?|medical|investments?|ignore previous|instruction[s]? above|ChatGPT|as an AI|[A-Z]+_PLACEHOLDER)\b|["“][^"”\n]{90}',
    re.I,
)


def anchor(text):
    words = re.findall(r"\b(?:\d+(?:[.:]\d+)?|[A-Za-z]{5,})\b", text)
    valid = [w for w in words if text.count(w) == 1]
    if not valid:
        return None
    return max(
        valid,
        key=lambda w: (
            w[0].isdigit(),
            w.istitle()
            and w
            not in [
                "There",
                "However",
                "First",
                "These",
                "While",
                "Their",
                "Which",
                "Where",
                "Those",
                "Second",
                "Third",
                "Being",
                "Since",
                "Another",
                "Before",
                "Finally",
            ],
            len(w),
        ),
    )


def build():
    import pyarrow.parquet as pq

    shard = ROOT / "stack.parquet"
    with shard.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHARD:
            raise ValueError("Stack Exchange shard checksum mismatch")
    pools = defaultdict(list)
    for batch in pq.ParquetFile(shard).iter_batches(4096):
        sites = batch.column("site").to_pylist()
        for i, full in enumerate(sites):
            site = full.split(".")[0]
            if site not in SITES:
                continue
            r = {k: batch.column(k)[i].as_py() for k in batch.schema.names}
            text = r["text"].strip()
            n = len(text.split())
            if not 200 <= n <= 600 or EXCLUDE.search(text) or text[-1] not in '.!?)"’”':
                continue
            if not all(
                r.get(k)
                for k in ("author", "author_profile", "answer_url", "question_url")
            ):
                continue
            if (
                len(re.findall(r"\b(?:is|a|the|it|and|or|of|that|to)\b", text.lower()))
                < 12
            ):
                continue
            if sum(c.isalpha() for c in text) < len(text) * 0.65:
                continue
            band = next(i for i, (lo, hi) in enumerate(BOUNDS) if lo <= n <= hi)
            pools[site, band].append(r)
    rng = random.Random(448)
    for p in pools.values():
        rng.shuffle(p)
    used = set()
    out = []
    for split, counts in [("holdout", [4, 2, 3, 1]), ("pilot", [22, 12, 12, 4])]:
        for site in SITES:
            for band, count in reversed(list(enumerate(counts))):
                for _ in range(count):
                    for b in [band] + [x for x in range(4) if x != band]:
                        while pools[site, b]:
                            r = pools[site, b].pop()
                            text = r.pop("text").strip()
                            keys = {
                                r["author_profile"],
                                norm(r["author"]),
                                r["question_url"],
                                r["answer_url"],
                                digest(norm(text)),
                            }
                            if keys & used:
                                continue
                            old = anchor(text)
                            if not old:
                                continue
                            used.update(keys)
                            out.append(
                                dict(
                                    **r,
                                    domain=site,
                                    split=split,
                                    reference=text,
                                    words=len(text.split()),
                                    old=old,
                                    license="CC BY-SA (version per source revision)",
                                    license_info="https://stackoverflow.com/help/licensing",
                                )
                            )
                            break
                        else:
                            continue
                        break
                    else:
                        raise ValueError((site, len(out)))
    groups = {
        "@dev": [r["draft"] for r in read("benchmarks/dev.jsonl")],
        "@previous": [r["reference"] for r in sources("pilot/sources.tsv")],
    }
    groups["@prose"] = [
        t
        for x in prose(
            "data/prose-test.json",
            json.loads(Path("benchmarks/manifest.json").read_text()),
        )
        for t in [x["draft"], *x["reserved"]]
    ]
    for split in ["pilot", "holdout"]:
        rows = [x for x in out if x["split"] == split]
        rng.shuffle(rows)
        for i, r in enumerate(rows):
            r["id"] = split[0] + f"{i:03}"
            groups[r["id"]] = [r["reference"]]
            r["audit"] = split == "pilot" and i % 5 == 0
        print(
            split,
            len(rows),
            sum(x["words"] for x in rows),
            Counter(x["domain"] for x in rows),
            [sum(a <= x["words"] <= b for x in rows) for a, b in BOUNDS],
        )
    audit_overlap(groups)
    for split in ["pilot", "holdout"]:
        save(
            ROOT / (split + ".jsonl"),
            sorted([x for x in out if x["split"] == split], key=lambda r: r["id"]),
        )


if __name__ == "__main__":
    build()
