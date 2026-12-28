"""Recover only omitted verification IDs from an otherwise valid batch."""

import argparse
import json

from compare_generators import strict_json
from fact_edits import VERIFY, validate_edit
from run_scale import MODELS, RUN, digest, packet, result


def missing(expected, partial):
    if not isinstance(partial, dict) or not partial or not set(partial) < set(expected):
        raise ValueError("Expected strict nonempty subset of IDs")
    validate_edit("verify", partial)
    return {k: v for k, v in expected.items() if k not in partial}


def complete(model, i):
    key, prompt = packet("verify", model, i)
    base = RUN / f"verify-{model}-{i:02}-{digest([MODELS[model], prompt])[:12]}"
    if base.with_suffix(".json").exists():
        raise ValueError("Already complete")
    partial = strict_json(base.with_suffix(".raw"))
    left = missing(key, partial)
    short = VERIFY + json.dumps(left, ensure_ascii=False)
    _, reply = result("verify", model, i, execute=True, subset=(left, short))
    combined = {**partial, **reply}
    if set(combined) != set(key):
        raise ValueError("Still incomplete")
    validate_edit("verify", combined)
    with base.with_suffix(".json").open("x") as f:
        json.dump(combined, f)
    result("verify", model, i)
    print("Recovered", list(left))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("model", choices=MODELS)
    p.add_argument("index", type=int, choices=range(25))
    a = p.parse_args()
    complete(a.model, a.index)
