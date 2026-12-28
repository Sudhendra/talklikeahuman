"""Export ten training pairs for one manual Pangram dashboard upload."""

import csv
import json
from pathlib import Path

from talklikeahuman.core import digest, read, REWRITE
from talklikeahuman.train.plan import MANIFEST, ROOT, reserve


def batch():
    files = json.loads(MANIFEST.read_text())["files"]
    plan = json.loads(Path("reports/preflight/inkling.json").read_text())

    def checked(name):
        items = read(ROOT / name)
        if digest(items) != files[name]["digest"] or digest(files) != plan["manifest"]:
            raise ValueError("Training data differs from preflight")
        return items

    meta = {x["family"]: x for x in checked("decisions.jsonl")}
    supervised = {x["family"]: x for x in checked("sft.jsonl")}
    excluded = reserve(supervised, meta)
    if excluded != set(plan["sft_dev"]):
        raise ValueError("Development split changed")
    selected = {}
    for fid in sorted(supervised.keys() - excluded, key=lambda x: digest(["web1", x])):
        selected.setdefault(meta[fid]["domain"], fid)
    for domain, fid in sorted(selected.items()):
        draft, source = supervised[fid]["messages"]
        if not draft["content"].startswith(REWRITE + "\n\n"):
            raise ValueError("Unexpected prompt")
        for role, text in [
            ("draft", draft["content"].removeprefix(REWRITE + "\n\n")),
            ("original", source["content"]),
        ]:
            words = len(text.split())
            if words < 50:
                raise ValueError("Below dashboard minimum")
            yield (
                {
                    "filename": f"{fid}-{role}.txt",
                    "domain": domain,
                    "words": words,
                    "credits_est": (words + 99) // 100,
                    "source": meta[fid]["source_url"],
                    "author": meta[fid]["author"],
                    "license": meta[fid]["metadata"]["current_license"],
                    "generator": meta[fid]["selection"]["generator"]
                    if role == "draft"
                    else "",
                },
                text,
            )


if __name__ == "__main__":
    pairs = list(batch())
    folder = Path("runs/pangram/web-01")
    folder.mkdir(parents=True, exist_ok=False)
    with (folder.parent / "web-01.csv").open("x", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, fieldnames=list(pairs[0][0]))
        writer.writeheader()
        for row, text in pairs:
            (folder / row["filename"]).write_text(text, encoding="utf8")
            writer.writerow(row)
    print(
        len(pairs),
        "files,",
        sum(row["credits_est"] for row, _ in pairs),
        "estimated web credits",
    )
