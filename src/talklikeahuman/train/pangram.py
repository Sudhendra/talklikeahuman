"""Recover reviewed, unmodified pairs for the standalone supervised run."""

from pathlib import Path

from ..core import digest, read
from ..data import instruction

REPORT = Path("reports/pangram")
BATCHES = tuple(f"web-{n:02}" for n in range(1, 7))


def batch_ids(name):
    return (REPORT / f"{name}.txt").read_text().split()


def original_pair(meta, source, review, swap_only):
    fid = meta["family"]
    # A rejected synthetic change never supplies training text. Only permit
    # reviewed cases where the objection concerned the proposed counterfactual.
    role = meta["role"]
    if role == "verification failed":
        if fid not in swap_only or meta["proposal"]["stage"] != "verification failed":
            raise ValueError(f"Unresolved verifier concern for {fid}")
    elif role not in {"sft", "fact"}:
        raise ValueError(f"Excluded source {fid}")
    if (
        source["split"] != "pilot"
        or source["id"] != fid
        or digest(source) != meta["source_hash"]
        or digest(review["candidates"]) != meta["review_digest"]
        or review["id"] != fid
        or review["reference"] != source["reference"]
    ):
        raise ValueError(f"Source or review changed for {fid}")
    candidate = review["candidates"]["codex"]
    if not candidate["eligible"] or candidate["votes"] != {"codex": "P", "gemini": "P"}:
        raise ValueError(f"Unapproved draft for {fid}")
    example = dict(
        family=fid,
        messages=instruction(candidate["text"])
        + [dict(role="assistant", content=source["reference"])],
    )
    return dict(meta, selection={"generator": "codex"}), example


def expanded_pairs(meta, dev):
    ids = [i for name in BATCHES[2:] for i in batch_ids(name)]
    if len(ids) != len(set(ids)) or set(ids) & dev:
        raise ValueError("Duplicate or development family in expansion")
    swap_only = set((REPORT / "swap-only.txt").read_text().split())
    if swap_only != {i for i in ids if meta[i]["role"] == "verification failed"}:
        raise ValueError("Check approved swap exclusions")
    sources = {r["id"]: r for r in read("data/scale/pilot.jsonl")}
    reviews = {r["id"]: r for r in read("data/scale/full/audited.jsonl")}
    return {i: original_pair(meta[i], sources[i], reviews[i], swap_only) for i in ids}
