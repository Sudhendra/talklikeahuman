"""Offline artifacts and a loopback-only provider. No external API clients."""

import csv
import hashlib
import http.client
import json
import time
from pathlib import Path

REWRITE = (
    "Rewrite the draft in natural, clear English. Keep its meaning, tone, factual details, "
    "qualifications, quotations and structure. Do not add information. Return only the rewritten draft."
)
DRAFTS = (
    "Rephrase this passage in a rather formal, stiff, bureaucratic style.",
    "Rephrase this passage as a polished but slightly wordy, impersonal AI assistant would.",
)
MODEL = "llama3.2:3b"


def digest(value):
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True).encode()
    ).hexdigest()


def read(path):
    """The rows of a file. A file that iCloud has moved off this Mac can come back short, so that is an error and not an empty list."""
    size = Path(path).stat().st_size
    data = Path(path).read_bytes()
    if len(data) < size:
        raise OSError(f"{path}: read {len(data)} of {size} bytes")
    return [json.loads(line) for line in data.decode("utf8").split("\n") if line.strip()]


def save(path, rows):
    path = Path(path)
    path.parent.mkdir(exist_ok=True, parents=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    with temp.open("w", encoding="utf8") as out:
        for row in rows:
            print(json.dumps(row, ensure_ascii=False, sort_keys=True), file=out)
    temp.replace(path)


def sources(path):
    with Path(path).open(encoding="utf8") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    if not rows or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("empty registry or duplicate id")
    for r in rows:
        if (
            not all(r.values())
            or r["role"] not in {"fact", "style", "sft"}
            or r["reference"].count(r["old"]) != 1
            or r["new"] in r["reference"]
        ):
            raise ValueError(f"invalid source {r['id']}")
    return rows


def draft_prompt(r, variant):
    if variant in (2, 3):
        style = (
            "Expand contractions and replace casual phrases with formal equivalents.",
            "Make this paragraph read like a polished email. Use complete sentences.",
        )[variant - 2]
        return (
            style
            + " Edit lightly, sentence by sentence. Keep all pronouns, numbers, dates, "
            "names, and conditions. Do not infer reasons or add background. "
            "Keep the exact phrase "
            + json.dumps(r["old"], ensure_ascii=False)
            + ". Respond only with the edited paragraph.\n\n"
            + r["reference"]
        )
    return (
        DRAFTS[variant]
        + " Change the wording but retain every detail, perspective, condition "
        "and degree of certainty. Keep the length similar. Do not add explanations. "
        "Include the following exact text once: "
        + json.dumps(r["old"], ensure_ascii=False)
        + ". Return only the rephrased passage.\n\n"
        + r["reference"]
    )


def local(prompt, seed, port=11434, limit=384):
    params = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "options": {"seed": seed, "num_predict": limit, "temperature": 0.45},
    }
    start = time.monotonic()
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=150)
    try:
        conn.request(
            "POST",
            "/api/chat",
            json.dumps(params),
            {"Content-Type": "application/json"},
        )
        res = conn.getresponse()
        if res.status != 200:
            raise RuntimeError(f"local Ollama HTTP {res.status}: {res.read()[:160]}")
        response = json.load(res)
    finally:
        conn.close()
    text = response["message"]["content"].strip()
    status = (
        "ok"
        if text and response.get("done_reason") == "stop"
        else ("empty" if not text else "truncated")
    )
    return dict(
        model=MODEL,
        prompt_hash=digest(prompt),
        seed=seed,
        text=text,
        status=status,
        tokens_in=response.get("prompt_eval_count"),
        tokens_out=response.get("eval_count"),
        latency_ms=round((time.monotonic() - start) * 1000),
        cost_usd=0,
    )


def generate(registry, out, port=11434, seed=42, variants=(0, 1)):
    rows = sources(registry)
    cached = read(out) if Path(out).exists() else []
    expected = [(r, v) for r in rows for v in variants]
    if len(cached) > len(expected):
        raise ValueError("unexpected cache rows")
    for i, (r, v) in enumerate(expected):
        prompt = draft_prompt(r, v)
        key = dict(
            id=r["id"],
            variant=v,
            source_hash=digest(r),
            model=MODEL,
            seed=seed + i,
            prompt_hash=digest(prompt),
        )
        if i < len(cached):
            if any(cached[i][k] != val for k, val in key.items()):
                raise ValueError("cache mismatch, use new output path")
            continue
        output = local(prompt, seed + i, port)
        cached.append({**key, **output})
        save(out, cached)
        print(r["id"], v, output["status"], flush=True)
