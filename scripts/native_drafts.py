"""Fresh test drafts from the frozen briefs. Astra writes half. A separate Claude agent writes the rest, for testing only."""

import csv
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from astra import DRAFT, EFFORT, HEADER, MODEL
from talklikeahuman.core import save

BRIEFS = Path(os.getenv("NATIVE_BRIEFS", "benchmarks/native/briefs.tsv"))
OUT = Path(os.getenv("NATIVE_DRAFTS", "data/native/train"))
RULE = DRAFT.replace("220 to 260", "200 to 300") + " No title, headings, bullets or bold. If a name is needed, invent one instead of leaving a placeholder."


def tasks(who):
    with BRIEFS.open() as f:
        return {r["id"]: r["brief"] + " " + RULE for r in csv.DictReader(f, delimiter="\t") if r["drafter"] == who}


def astra(part, rows):
    raw = (OUT / f"astra-{part}.raw").resolve()
    if not raw.exists():
        cmd = "codex exec --ignore-user-config --no-read-memories --no-subagents --web-search disabled --sandbox read-only --ephemeral --color never".split()
        with raw.with_suffix(".log").open("w") as log:
            subprocess.run([*cmd, "--effort", EFFORT, "-m", MODEL, "-o", str(raw), "-"], input=HEADER + json.dumps(rows), text=True, cwd=OUT, stdout=subprocess.DEVNULL, stderr=log, check=True, timeout=600)
    return json.loads(raw.read_text())


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if sys.argv[1:] == ["ask"]:
        (OUT / "claude-tasks.json").write_text(json.dumps(tasks("claude"), indent=1))
        rows = list(tasks("astra").items())
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(lambda i: astra(i, dict(rows[i * 5 : i * 5 + 5])), range(4)))
        return
    text = {k: (v, "astra") for i in range(4) for k, v in json.loads((OUT / f"astra-{i}.raw").read_text()).items()}
    text |= {k: (v, "claude") for k, v in json.loads((OUT / "claude.json").read_text()).items()}
    with BRIEFS.open() as f:
        rows = [dict(id=r["id"], genre=r["genre"], drafter=r["drafter"], draft=text[r["id"]][0].strip()) for r in csv.DictReader(f, delimiter="\t")]
    if any(text[r["id"]][1] != r["drafter"] for r in rows):
        raise ValueError("Drafter mismatch")
    save(OUT / "drafts.jsonl", rows)
    print(len(rows), sorted(len(r["draft"].split()) for r in rows))


if __name__ == "__main__":
    main()
