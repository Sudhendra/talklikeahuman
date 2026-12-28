"""Render the actual JSONL rows with the account metadata kept out of prompts."""

import json
from pathlib import Path
from build_training import OUT, REPORT
from talklikeahuman.core import digest, read
from talklikeahuman.data import validate


def render():
    manifest = json.loads((REPORT / "training.json").read_text())

    def rows(filename):
        data = read(OUT / filename)
        if digest(data) != manifest["files"][filename]["digest"]:
            raise ValueError("Training file changed")
        return data

    sft = rows("sft.jsonl")
    control = rows("control.dpo.jsonl")
    reversal = rows("reversal.dpo.jsonl")
    validate(sft, control, reversal)
    meta = {}
    for d in rows("decisions.jsonl"):
        if not d["selection"]:
            continue
        sid, role, info = d["family"], d["role"], d["selection"]
        idx = info["row"]
        rec = dict(
            row=idx,
            role=role,
            domain=d["domain"],
            author=d["author"],
            url=d["source_url"],
            license=d["metadata"]["current_license"],
        )
        if role == "sft":
            if sft[idx]["family"] != sid:
                raise ValueError("SFT mismatch")
            rec.update(generator=info["generator"])
        else:
            axis, old, new = d["proposal"]["edit"]
            terms = [old, new] if info["first_world"] == "original" else [new, old]
            generators = ["codex", "gemini"]
            if info["first_generator"] == "gemini":
                generators.reverse()
            rec.update(terms=terms, generators=generators, axis=axis)
            for row, k in [
                (control[idx], 0),
                (control[idx + 1], 0),
                (reversal[idx + 1], 1),
            ]:
                text = row["prompt"][0]["content"].split("\n\n", 1)[1]
                if (
                    row["family"] != sid
                    or text.count(terms[k]) != 1
                    or row["chosen"].count(terms[k]) != 1
                    or row["rejected"].count(terms[1 - k]) != 1
                ):
                    raise ValueError("Fact direction mismatch")
        meta[sid] = rec
    if len(meta) != len(sft) + len(control) // 2:
        raise ValueError("Incorrect metadata count")

    def example(role, ids):
        return next(
            s for s in ids + sorted(meta) if s in meta and meta[s]["role"] == role
        )

    payload = dict(
        sft=sft,
        control=control,
        reversal=reversal,
        meta=meta,
        sampleFact=example(
            "fact", ["p461", "p302", "p035", "p335", "p164", "p022", "p312", "p198"]
        ),
        sampleSft=example("sft", ["p414", "p035", "p030", "p110", "p095"]),
    )
    template = Path("scripts/training.html").read_text()
    (OUT / "examples.html").write_text(
        template.replace(
            "__PAYLOAD__",
            json.dumps(payload, ensure_ascii=False).replace("<", "\\u003c"),
        )
    )
    print(payload["sampleFact"], payload["sampleSft"])


if __name__ == "__main__":
    render()
