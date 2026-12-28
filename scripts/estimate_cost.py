"""Offline planning calculator. No network access, credentials, or paid actions."""
import argparse
from decimal import Decimal, ROUND_CEILING

# USD per million standard input/output tokens, checked 2026-12-28.
RATES = {"glm": (Decimal("0.15"), Decimal("0.50")),
         "inkling": (Decimal("0.30"), Decimal("1.00"))}


def inference(model, calls, tokens_in, tokens_out):
    prompt, generation = RATES[model]
    return calls * (tokens_in * prompt + tokens_out * generation) / 1_000_000


def nonnegative(value):
    number = int(value)
    if number < 0:
        raise argparse.ArgumentTypeError("counts must be nonnegative")
    return number


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name, default, description in (
        ("sources", 0, "source documents sent to paid GLM for draft generation"),
        ("drafts", 2, "paid draft calls per paid source"),
        ("checks", 0, "paid GLM screening calls"),
        ("baseline", 0, "standard Inkling base inference calls"),
        ("input", 800, "input tokens per draft or baseline"),
        ("output", 900, "billable output tokens per draft or baseline including reasoning"),
        ("check-input", 1600, "input tokens per screening call"),
        ("check-output", 300, "billable output tokens per screening call"),
        ("reserve", 25, "percent additional inference usage allowance"),
        ("scans", 0, "total Pangram API calls across all arms"),
        ("words", 518, "average words per scanned text"),
    ):
        parser.add_argument("--" + name, type=nonnegative, default=default, help=description)
    a = parser.parse_args()
    if a.scans and not a.words:
        parser.error("provide a positive word count for scans")
    items = {
        "GLM draft generation": inference("glm", a.sources * a.drafts, a.input, a.output),
        "GLM triage": inference("glm", a.checks, a.check_input, a.check_output),
        "Inkling base inference": inference("inkling", a.baseline, a.input, a.output),
    }
    for label, cost in items.items():
        print(f"{label:28} ${cost:.4f}")
    subtotal = sum(items.values())
    scans = Decimal("0.05") * a.scans * a.words / 100
    total = subtotal * (100 + a.reserve) / 100 + scans
    print(f"Inference subtotal           ${subtotal:.4f}")
    print(f"Pangram at linear word rate  ${scans:.4f}")
    print(f"Plan incl. {a.reserve}% inference reserve  ${total.quantize(Decimal('0.01'), rounding=ROUND_CEILING)}")
    print("Assumes eligible free training and in-session checkpoint sampling.")
    print("Excludes tax, rounding by provider, minimum purchases, labor, hosting and other APIs.")


if __name__ == "__main__":
    main()
