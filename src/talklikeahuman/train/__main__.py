"""Inkling preflight, offline rehearsal and explicit free-only execution."""

import argparse
import json
from pathlib import Path
from .account import key
from .codec import CACHE, Codec
from .plan import Plan, load
from .engine import live
from ..data import instruction


def smoke():
    codec = Codec()

    def row(text, reply):
        return codec.encode(instruction(text) + [dict(role="assistant", content=reply)])

    return Plan(
        [[row("The bus made its arrival at noon.", "The bus arrived at noon.")]],
        [
            [
                row(
                    "The library will commence operations at nine.",
                    "The library opens at nine.",
                )
            ]
        ],
        [],
        [],
        [],
        {"synthetic": True},
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "stage",
        nargs="?",
        default="plan",
        choices=["plan", "rehearse", "smoke", "sft", "compare"],
    )
    p.add_argument("--out", type=Path)
    p.add_argument("--env-file", type=Path)
    p.add_argument(
        "--pangram",
        action="store_true",
        help="Use only reviewed Pangram training pairs for plan or sft",
    )
    p.add_argument(
        "--execute-free",
        action="store_true",
        help="Create a real serverless session on the free tier",
    )
    p.add_argument(
        "--data-cleared",
        action="store_true",
        help="Confirm rights and quality review for the selected local training data",
    )
    args = p.parse_args()
    if args.pangram and args.stage not in {"plan", "sft"}:
        p.error("The Pangram subset supports only plan and sft")
    remote = args.stage in {"smoke", "sft", "compare"}
    if remote != args.execute_free:
        p.error("Only live commands require --execute-free")
    if args.stage in {"sft", "compare"} and not args.data_cleared:
        p.error("Real corpus requires --data-cleared")
    if args.stage == "plan":
        print(json.dumps(load(CACHE, pangram=args.pangram).report, indent=2))
        return
    if not args.out or args.out.exists():
        p.error("Choose a fresh --out directory")
    plan = smoke() if args.stage == "smoke" else load(pangram=args.pangram)
    if remote and args.stage != "smoke":
        frozen = (
            "reports/pangram/inkling.json"
            if args.pangram
            else "reports/preflight/inkling.json"
        )
        if plan.report != json.loads(Path(frozen).read_text()):
            raise ValueError("Plan drift. Inspect offline preflight first.")
    args.out.mkdir(parents=True)
    (args.out / "plan.json").write_text(json.dumps(plan.report, indent=2))
    if remote:
        live(plan, args.stage, key(args.env_file), args.out)
    else:
        from .rehearse import run

        run(plan, args.out)


if __name__ == "__main__":
    main()
