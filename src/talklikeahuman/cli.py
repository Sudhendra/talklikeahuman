"""Entry points. Only explicit 'local' and 'generate' modes contact loopback."""

import argparse
import csv
import json
from pathlib import Path
from . import core, data, eval


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="cmd", required=True)
    p = commands.add_parser(
        "generate", help="four prompts per source using local Ollama"
    )
    p.add_argument("--folder", default=Path("pilot"), type=Path)
    p.add_argument("--port", type=int, default=11434)
    p.add_argument("--out", type=Path, required=True)
    for name in ("requests", "review"):
        p = commands.add_parser(name)
        p.add_argument("--folder", type=Path, default=Path("pilot"))
        p.add_argument("--out", type=Path, required=True)
        if name == "review":
            p.add_argument("--answers", type=Path)
            p.add_argument("--model")
    p = commands.add_parser(
        "build", help="validate reviewed candidates and export matched datasets"
    )
    p.add_argument("--folder", type=Path, default=Path("pilot"))
    p.add_argument("--prose", type=Path, default=Path("data/prose-test.json"))
    p.add_argument("--out", type=Path, default=Path("runs/pilot"))
    p = commands.add_parser("eval")
    p.add_argument(
        "--suite",
        choices=["fixtures", "prose", "original30", "dev", "jsonl", "csv"],
        default="fixtures",
    )
    p.add_argument("--file", type=Path)
    p.add_argument("--provider", choices=["replay", "copy", "local"], default="replay")
    p.add_argument("--port", type=int, default=11434)
    p.add_argument("--out", type=Path, required=True)
    p = commands.add_parser("blind")
    for key in ("items", "a", "b", "out"):
        p.add_argument("--" + key, type=Path, required=True)
    p = commands.add_parser("compare")
    for key in ("ratings", "key"):
        p.add_argument("--" + key, type=Path, required=True)
    args = parser.parse_args()
    if args.cmd == "requests":
        data.packet(args.folder, args.out)
        return
    if args.cmd == "review":
        data.prepare_review(args.folder, args.out, args.answers, args.model)
        return
    if args.cmd == "generate":
        for name, variants in [("drafts", (0, 1)), ("light", (2, 3))]:
            core.generate(
                args.folder / "sources.tsv",
                args.out / (name + ".jsonl"),
                args.port,
                variants=variants,
            )
        rows = core.read(args.out / "drafts.jsonl") + core.read(
            args.out / "light.jsonl"
        )
        print("Review hash", data.review_hash(rows))
        return
    if args.cmd == "build":
        result = data.build(args.folder, args.out, args.prose)
    elif args.cmd == "eval":
        if args.suite == "fixtures":
            items = eval.fixtures("benchmarks/fixtures.tsv")
        elif args.suite == "dev":
            items = core.read("benchmarks/dev.jsonl")
        elif args.suite == "original30":
            items = eval.original30()
        elif args.suite == "prose":
            items = eval.prose(
                args.file or "data/prose-test.json",
                json.loads(Path("benchmarks/manifest.json").read_text()),
            )
        elif not args.file:
            parser.error("--file required for custom suites")
        elif args.suite == "csv":
            with args.file.open(encoding="utf-8-sig") as f:
                items = [
                    dict(
                        id=x["sample_id"], draft=x["input_text"], text=x["output_text"]
                    )
                    for x in csv.DictReader(f)
                ]
        else:
            items = core.read(args.file)
        if args.provider == "replay" and any("text" not in x for x in items):
            parser.error(
                "replay needs predictions in text. Choose --provider copy or local"
            )
        result = eval.run(items, args.out, args.provider, port=args.port)
        if args.suite == "dev":
            result["exact_twins"] = eval.twins(
                items, core.read(args.out / "predictions.jsonl")
            )
    elif args.cmd == "blind":
        eval.blind(
            core.read(args.items), core.read(args.a), core.read(args.b), args.out
        )
        return
    else:
        result = eval.compare(core.read(args.ratings), core.read(args.key))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
