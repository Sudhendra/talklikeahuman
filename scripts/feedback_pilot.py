"""Prepare a development-only Pangram experiment. No network or score optimization."""

from collections import defaultdict
from pathlib import Path
import json
from talklikeahuman.core import read, save, digest, REWRITE
from talklikeahuman.train.plan import ROOT, MANIFEST


def prepare():
    report = Path("reports/preflight")
    plan = json.loads((report / "inkling.json").read_text())
    files = json.loads(MANIFEST.read_text())["files"]
    if plan["manifest"] != digest(files):
        raise ValueError("manifest drift")

    def checked(name):
        rows = read(ROOT / name)
        if digest(rows) != files[name]["digest"]:
            raise ValueError("input drift")
        return rows

    decisions = {d["family"]: d for d in checked("decisions.jsonl")}
    pool = defaultdict(list)
    for rec in checked("sft.jsonl"):
        fid = rec["family"]
        if fid in plan["sft_dev"]:
            pool[decisions[fid]["domain"]].append(rec)
    if len(pool) != 10 or any(len(rows) != 2 for rows in pool.values()):
        raise ValueError("expected two dev items per domain")
    rows = []
    for domain, options in sorted(pool.items()):
        rec = min(options, key=lambda x: digest(["feedback-01", x["family"]]))
        fid = rec["family"]
        draft, target = rec["messages"]
        if not draft["content"].startswith(REWRITE + "\n\n"):
            raise ValueError("unknown instruction")
        rows.append(
            dict(
                family=fid,
                domain=domain,
                generator=decisions[fid]["selection"]["generator"],
                draft=draft["content"][len(REWRITE) + 2 :],
                source_control=target["content"],
                source_url=decisions[fid]["source_url"],
                first=None,
                second_plain=None,
                second_feedback=None,
            )
        )
    packet = Path("runs/feedback/dev-only.jsonl")
    if packet.exists():
        if read(packet) != rows:
            raise FileExistsError("Preserving modified feedback packet")
    else:
        save(packet, rows)
    summary = dict(
        ids=[r["family"] for r in rows],
        scans_planned=len(rows) * 5,
        scans_run=0,
        source_words=sum(len(r["source_control"].split()) for r in rows),
        draft_words=sum(len(r["draft"].split()) for r in rows),
    )
    (report / "feedback.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(summary)


if __name__ == "__main__":
    prepare()
