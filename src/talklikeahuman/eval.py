"""Document-level triage. A clean lexical screen is never a factual verdict."""

from collections import Counter, defaultdict
import hashlib
import json
import random
import re
import statistics
import unicodedata
from pathlib import Path
from .core import REWRITE, digest, local, read, save

PATTERNS = {
    "quantity": r"(?<!\w)[$€£]?\d+(?:[.,:]\d+)*(?:%|\s+(?:bytes?|bits?|kg|km|miles?|seconds?|minutes?|hours?|days?|weeks?|mg|pixels?))?(?!\w)",
    "negation": r"\b(?:no|none|never|without|cannot|not|neither|nobody|nothing|nowhere)\b|n['’]t\b",
    "modality": r"\b(?:may|could|might|should|must|would|will|possibly|probably|likely|perhaps|only|if|unless|under|over)\b",
    "time": r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\b",
    "url": r"https?://[^\s<>]+(?<![.,!?])",
    "quote": r'["“][^"”\n]+["”]',
    "placeholder": r"\{[^{}\n]+\}|\[[^\]\n]+\]",
    "list": r"(?m)^\s*(?:[-*•]|\d+[.)])(?=\s)",
}


def norm(s):
    return " ".join(unicodedata.normalize("NFKC", s).lower().split())


def grams(s, n=5):
    w = norm(s).split()
    return {tuple(w[i : i + n]) for i in range(len(w) - n + 1)}


def check(source, text):
    issues = {}
    for name, p in PATTERNS.items():

        def tokens(s):
            return Counter(
                re.findall(p, s, 0 if name in {"url", "quote", "placeholder"} else re.I)
            )

        a, b = tokens(source), tokens(text)
        if a != b:
            issues[name] = dict(
                lost=list((a - b).elements()), added=list((b - a).elements())
            )
    names = set(re.findall(r"(?<![.!?]) (?P<name>[A-Z][a-zA-Z]{2,})\b", source))
    lost = sorted(n for n in names if n not in text)
    if lost:
        issues["name"] = lost
    a, b = grams(source), grams(text)
    ratio = len(text.split()) / max(1, len(source.split()))
    if not 0.7 <= ratio <= 1.3:
        issues["length"] = round(ratio, 3)
    if norm(source) == norm(text):
        issues["copy"] = True
    if len(text.split()) > 20 and len(b) < 0.8 * (len(text.split()) - 4):
        issues["repetition"] = True
    return dict(
        flags=issues,
        length_ratio=round(ratio, 3),
        shared_5grams=round(len(a & b) / max(1, len(a)), 3),
    )


def original30(folder=Path("benchmarks/original30")):
    manifest = json.loads((folder / "manifest.json").read_text())
    for name in ("briefs.tsv", "drafts.jsonl"):
        if (
            hashlib.sha256((folder / name).read_bytes()).hexdigest()
            != manifest["sha256"][name]
        ):
            raise ValueError(f"Original30 hash mismatch for {name}")
    rows = read(folder / "drafts.jsonl")
    if len(rows) != manifest["count"] or len({r["family"] for r in rows}) != 30:
        raise ValueError("Invalid Original30 families")
    return rows


def prose(path, manifest):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != manifest["sha256"]:
        raise ValueError("benchmark hash mismatch")
    data = json.loads(raw)
    items = data["items"]
    if len(items) != manifest["count"] or len({x["id"] for x in items}) != len(items):
        raise ValueError("incomplete benchmark")
    return [
        dict(
            id=x["id"],
            family=x["id"],
            draft=x["draft"],
            instruction=data["instruction"],
            reserved=[x["source"]["text"]] + [r["text"] for r in x["replies"].values()],
        )
        for x in items
    ]


def run(items, path, provider="replay", seed=42, port=11434):
    """Resume on exact input, model, config and ordered ID matches."""
    if not items or len({i["id"] for i in items}) != len(items):
        raise ValueError("empty or duplicate eval IDs")
    if provider not in ("local", "copy", "replay"):
        raise ValueError("offline providers only")
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    meta = dict(
        version=1,
        provider=provider,
        seed=seed,
        inputs=digest(items),
        default_prompt=REWRITE,
        model="llama3.2:3b" if provider == "local" else provider,
        limit=2048,
        temperature=0.45,
    )
    cfg = path / "manifest.json"
    if cfg.exists() and json.loads(cfg.read_text()) != meta:
        raise ValueError("stale eval cache")
    cfg.write_text(json.dumps(meta, indent=2) + "\n")
    cache = path / "predictions.jsonl"
    preds = read(cache) if cache.exists() else []
    if len(preds) > len(items):
        raise ValueError("unexpected predictions")
    for i, item in enumerate(items):
        if i < len(preds):
            if preds[i]["id"] != item["id"] or preds[i]["config"] != digest(meta):
                raise ValueError("wrong cached prediction")
            continue
        src = item["draft"]
        if provider == "local":
            prompt = item.get("instruction", REWRITE + "\n\n") + src
            try:
                output = local(prompt, seed + i, port, limit=2048)
            except (OSError, RuntimeError) as e:
                output = dict(status="infra", text="", error=str(e))
        else:
            text = src if provider == "copy" else item["text"]
            status = "ok" if provider == "copy" else item.get("status", "ok")
            output = dict(text=text, status=status if text.strip() else "empty")
        preds.append(dict(**output, id=item["id"], config=digest(meta)))
        save(cache, preds)
    audits = [
        dict(id=x["id"], status=p["status"], **check(x["draft"], p["text"]))
        for x, p in zip(items, preds, strict=True)
    ]
    save(path / "audits.jsonl", audits)
    counts = Counter(f for r in audits for f in r["flags"])
    result = dict(
        total=len(items),
        statuses=Counter(r["status"] for r in audits),
        flags=counts,
        unflagged=sum(r["status"] == "ok" and not r["flags"] for r in audits),
    )
    (path / "metrics.json").write_text(
        json.dumps(result, sort_keys=True, indent=2) + "\n"
    )
    return result


def blind(items, a, b, out, seed=42):
    ids = [x["id"] for x in items]
    for arm in (a, b):
        if [x["id"] for x in arm] != ids:
            raise ValueError("unpaired arms")
    rng = random.Random(seed)
    packet = []
    key = []
    for item, left, right in zip(items, a, b, strict=True):
        swap = rng.choice([True, False])
        if swap:
            left, right = right, left
        code = f"{rng.getrandbits(64):016x}"
        packet.append(
            dict(
                code=code,
                draft=item["draft"],
                left=left["text"],
                right=right["text"],
                choice=None,
                left_factual=None,
                right_factual=None,
            )
        )
        key.append(
            dict(
                code=code,
                id=item["id"],
                family=item.get("family", item["id"]),
                swap=swap,
                left_ok=left["status"] == "ok",
                right_ok=right["status"] == "ok",
            )
        )
    rng.shuffle(packet)
    save(Path(out) / "packet.jsonl", packet)
    save(Path(out) / "key.jsonl", key)


def compare(packet, key, seed=42):
    """Positive values favor B. Resample families to keep twins together."""
    rng = random.Random(seed)
    reviews = {x["code"]: x for x in packet}
    if (
        not key
        or len(packet) != len(key)
        or len(reviews) != len(key)
        or set(reviews) != {x["code"] for x in key}
    ):
        raise ValueError("incomplete or duplicate ratings")
    grouped = defaultdict(list)
    for k in key:
        r = reviews[k["code"]]
        if r["choice"] not in ("left", "right", "tie") or any(
            not isinstance(r[s + "_factual"], bool) for s in ("left", "right")
        ):
            raise ValueError("incomplete judgment")
        sign = -1 if k["swap"] else 1
        a, b = [int(k[s + "_ok"] and r[s + "_factual"]) for s in ("left", "right")]
        score = {"right": 0.5, "left": -0.5, "tie": 0}[r["choice"]]
        grouped[k["family"]].append(((b - a) * sign, 0.5 + sign * score))
    result = {"families": len(grouped)}
    for index, metric in enumerate(("fidelity_delta", "b_preference")):
        vals = [statistics.mean(pair[index] for pair in g) for g in grouped.values()]
        samples = sorted(
            sum(rng.choices(vals, k=len(vals))) / len(vals) for _ in range(10000)
        )
        result[metric] = [samples[249], statistics.mean(vals), samples[9749]]
    return result


def fixtures(path):
    import csv

    with Path(path).open(encoding="utf8") as f:
        return [
            dict(id=f"fixture{i}", **row)
            for i, row in enumerate(csv.DictReader(f, delimiter="\t"))
        ]


def twins(items, preds):
    """Exact anchors are a lower-level diagnostic. Allow no substring matches."""
    families = defaultdict(list)
    for item, p in zip(items, preds, strict=True):
        if item["id"] != p["id"]:
            raise ValueError("misaligned inputs")

        def present(x):
            return bool(
                re.search(r"(?<!\w)" + re.escape(x) + r"(?!\w)", p["text"], re.I)
            )

        families[item["family"]].append(
            p["status"] == "ok"
            and present(item["expected"])
            and not present(item["foil"])
        )
    if any(len(xs) != 2 for xs in families.values()):
        raise ValueError("incomplete twin family")
    return {family: all(xs) for family, xs in families.items()}
