"""Free checks behind the second review: can small repairs save a human-sounding rewrite, can Inkling judge meaning when it may reason, does cooler sampling help?

run samples in one free Fireworks run, mend and judge use Astra, texts prepares EcoSlop, report prints. Nothing here trains."""

import argparse
import json
import random
import re
from collections import Counter, deque
from pathlib import Path

import native_round as r1
import native_train
from native_judge import JUDGE, points, shaped
from native_pairs import HEAD, ask, chunks, overlap, pack, run
from native_prefer import reading
from native_tighten import guard
from talklikeahuman.core import read, save

RUN = Path("runs/probe")
FIRST = Path("runs/native-first/eval")
COOL = {"epoch1": (0.4, 0.7), "round1": (0.7,)}
MEND = HEAD + (
    "Each item has a draft, a rewrite of it, and the places where the rewrite says something the draft does not. Return {id: the full "
    "rewrite, corrected, with paragraph breaks as \\n\\n}. Fix every listed place by changing as few words as possible, in the "
    "rewrite's own plain voice. Do not bring back the draft's phrasing. Leave every other word exactly as it is, even if you would "
    "write it differently.\n\n"
)
SELF = (
    "Below is a draft and a rewrite of it. The rewrite should say exactly what the draft says in different words, but it may contain "
    "slips: a fact, amount, order, condition, speaker, degree of certainty or piece of advice that is lost, added or changed. "
    "First find every slip by checking each claim both ways. Then return the full rewrite with only those slips fixed, changing as few "
    "words as possible, in the rewrite's own plain voice. Do not bring back the draft's phrasing. Leave every other word exactly as it "
    "is. Return only the corrected rewrite.\n\nDRAFT:\n{draft}\n\nREWRITE:\n{rewrite}"
)


def items():
    """22 first-test rewrites Pangram labelled Human that Astra says changed the meaning, then 38 near misses from round 1."""
    key, votes, labels = (json.loads((FIRST / f"{f}.json").read_text()) for f in ("key", "judge", "labels"))
    source = {d["id"]: d["draft"] for d in read("data/native/train/drafts.jsonl")}
    out = []
    for c in sorted(key):
        if labels.get(c) == "Human" and points(votes[c])[0] < 2:
            out.append(dict(id=c, group="human", draft=source[key[c]["id"]], rewrite=key[c]["text"], found=[d for v in votes[c] if v for d in v["differences"] if d["size"] == "clear"]))
    near = near_misses()
    print("near misses to draw from", len(near))
    return out + random.Random(3).sample(near, 38)


def near_misses():
    """Round 1 rewrites above the EcoSlop cut in which Astra's first reading found one to three clear errors."""
    fresh, info = r1.fresh(), {d["id"]: d for d in read(r1.OUT / "drafts.jsonl")}
    seen = {r["code"]: r["pg41_logit"] for r in read(r1.RUN / "signal-scores.jsonl")}
    near = {}
    for f in Path("runs/native").glob("prefer0-codex-*.json"):
        try:
            got = json.loads(f.read_text())
        except ValueError:
            continue
        for c, v in got.items():
            if c in fresh and shaped(v) and seen[c] >= r1.cut(29):
                clear = [d for d in v["differences"] if d["size"] == "clear"]
                if 1 <= len(clear) <= 3:
                    d = info[fresh[c]["id"]]
                    near[c] = dict(id=c.replace("~", "v"), group="near", draft=d["draft"], rewrite=fresh[c]["text"], found=clear, source=d["id"], genre=d["genre"], signal=seen[c])
    return [near[c] for c in sorted(near)]


def think(sampler, codec, loop, prompts, effort, name, seeds=1, most=6000):
    """Ask the untouched Inkling, allowed to reason first. The reasoning is saved beside the final message, each answer as it comes in."""
    import fireworks.training.sdk as sdk

    from talklikeahuman.train.patch import answer
    from talklikeahuman.train.rollout import STOP

    out, pending = [], deque()
    saved = (RUN / f"{name}.jsonl").open("w")

    def collect():
        i, k, request = pending.popleft()
        try:
            (seq,) = request.result(timeout=900).sequences
            raw = codec.tok.decode(list(seq.tokens), skip_special_tokens=False)
            found = re.findall(r"<\|content_text\|>(.*?)(?:<\|end_message\|>|$)", raw, re.S)
            text = found[-1].replace(STOP, "").strip() if found else ""
            status = "ok" if seq.stop_reason == "stop" and text and "<|" not in text else "broken"
            out.append(dict(id=i, sample=k, status=status, text=text, thinking=answer(raw)[1], tokens=len(seq.tokens)))
        except Exception as e:
            out.append(dict(id=i, sample=k, status=type(e).__name__, text="", tokens=0))
        print(json.dumps(out[-1], ensure_ascii=False), file=saved, flush=True)

    for n, (i, p) in enumerate(prompts.items()):
        ids = codec.tok.encode(codec.template.render(messages=[dict(role="user", content=p)], add_generation_prompt=True, reasoning_effort=effort), add_special_tokens=False).ids
        for k in range(seeds):
            if n % 20 == 0:
                loop.active()
            params = sdk.SamplingParams(max_tokens=most, temperature=0.6, top_p=0.95, seed=1000 * k + n, stop=[STOP])
            pending.append((i, k, sampler.sample(prompt=sdk.ModelInput.from_ints(ids), num_samples=1, sampling_params=params)))
            if len(pending) >= 96:
                collect()
    while pending:
        collect()
    saved.close()
    loop.log("asked", name=name, status=dict(Counter(r["status"] for r in out)), tokens=sum(r["tokens"] for r in out))


def exam():
    """60 rewrites Astra's majority called faithful and 60 it did not, from the judge's old test set."""
    rows, rng = [r for r in read("data/native/meaning/rows.jsonl") if r["set"] == "test"], random.Random(4)
    return {r["id"]: r for k in (True, False) for r in rng.sample([r for r in rows if r["keeps"] is k], 60)}


def sample(env):
    RUN.mkdir(exist_ok=True)
    if not (RUN / "items.jsonl").exists():
        save(RUN / "items.jsonl", items())
    todo, held = read(RUN / "items.jsonl"), [r for r in read(r1.OUT / "drafts.jsonl") if r["held"]]
    states = {"epoch1": native_train.saved("epoch1")[0]}
    (states["round1"],) = [e["path"] for e in map(json.loads, (r1.RUN / "train/events.jsonl").open()) if e["event"] == "state" and e["name"] == "round1"]
    with r1.free_run(env, RUN / f"sample{len(list(RUN.glob('sample*')))}") as (codec, trainer, loop, rewrite):
        base = loop.sampler("base")
        # At medium effort 28 of 60 answers ran out of room (runs/probe/self.jsonl), so this asks for less thinking.
        think(base, codec, loop, {r["id"]: SELF.replace("{draft}", r["draft"]).replace("{rewrite}", r["rewrite"]) for r in todo}, "low", "self-low")
        for name, temps in COOL.items():
            trainer.load_state(states[name]).result()
            for t in temps:
                rewrite(f"{name}-{int(10 * t)}", held, dict(temperature=t, seeds=1, passes=1, inflight=60))
        think(base, codec, loop, {i: pack(JUDGE, {"a": dict(draft=r["draft"], rewrite=r["rewrite"])}) for i, r in exam().items()}, "low", "judge")


def mend(workers):
    """Astra makes the smallest fix it can, given the list it already wrote."""
    guard()
    todo = {r["id"]: dict(draft=r["draft"], rewrite=r["rewrite"], places=[dict(draft=d["draft"], rewrite=d["rewrite"]) for d in r["found"]]) for r in read(RUN / "items.jsonl")}
    got = {}
    for reply in run([lambda b=b: ask("codex", "patch", pack(MEND, {c: todo[c] for c in b}), b, lambda v: isinstance(v, str) and len(v) > 200) for b in chunks(sorted(todo), 3)], workers):
        got.update(reply or {})
    save(RUN / "mend.jsonl", [dict(id=c, text=t) for c, t in sorted(got.items())])
    print("mended", len(got), "of", len(todo))


def again(workers):
    """A second fix for those that still fail, from the readings of the first one. Two new readings decide, a third if they disagree."""
    source, votes, first = {r["id"]: r for r in read(RUN / "items.jsonl")}, json.loads((RUN / "votes.json").read_text()), {r["id"]: r["text"] for r in read(RUN / "mend.jsonl")}
    todo = {}
    for c, v in votes.items():
        if c.endswith("~0") and sum(bool(x and x["faithful"]) for x in v) < 2:
            clear = [dict(draft=d["draft"], rewrite=d["rewrite"]) for x in v if x for d in x["differences"] if d["size"] == "clear"]
            todo[c[:-2]] = dict(draft=source[c[:-2]]["draft"], rewrite=first[c[:-2]], places=clear)
    got = {}
    for reply in run([lambda b=b: ask("codex", "patch", pack(MEND, {c: todo[c] for c in b}), b, lambda v: isinstance(v, str) and len(v) > 200) for b in chunks(sorted(todo), 3)], workers):
        got.update(reply or {})
    items = {f"{c}~6": dict(draft=todo[c]["draft"], rewrite=x) for c, x in got.items()}
    read_ = [reading(k, items, workers) for k in (0, 1)]
    split = {c: items[c] for c in items if len({bool(g.get(c, {}).get("faithful")) for g in read_}) == 2}
    read_.append(reading(2, split, workers) if split else {})
    good = {c for c in items if sum(bool(g.get(c, {}).get("faithful")) for g in read_) >= 2}
    save(RUN / "again.jsonl", [dict(id=c, text=x, faithful=f"{c}~6" in good, kept_words=round(overlap(x, source[c]["rewrite"]), 3)) for c, x in sorted(got.items())])
    final = {**first, **got}
    save(RUN / "final.jsonl", [dict(id=c, text=x, faithful=c not in todo or f"{c}~6" in good) for c, x in sorted(final.items())])
    print("second fix", len(got), "of", len(todo), "now faithful", dict(Counter(source[c[:-2]]["group"] for c in good)), "of", dict(Counter(source[c]["group"] for c in todo)))


def arms():
    """Every text to judge, by a code the reader cannot decode."""
    out, source = {}, {r["id"]: r for r in read(RUN / "items.jsonl")}
    for arm in ("mend", "self", "self-low"):
        for r in read(RUN / f"{arm}.jsonl") if (RUN / f"{arm}.jsonl").exists() else []:
            if r.get("status", "ok") == "ok":
                out[f"{r['id']}~{dict(mend=0, self=1).get(arm, 7)}"] = dict(arm=f"{arm}-{source[r['id']]['group']}", id=r["id"], draft=source[r["id"]]["draft"], rewrite=r["text"])
    drafts = r1.sources()
    for r in [r for f in sorted(RUN.glob("sample*/samples.jsonl")) for r in read(f)]:
        if r["status"] == "ok":
            out[f"{r['id']}~{2 + sorted(f'{n}-{int(10 * t)}' for n, ts in COOL.items() for t in ts).index(r['condition'])}"] = dict(arm=r["condition"], id=r["id"], draft=drafts[r["id"]], rewrite=r["text"])
    return out


def judge(workers):
    """Two readings of each text, and a third where they disagree. Two votes to pass, as in the race and round 1. One kind of text at a time, so what is finished can be read early."""
    texts, votes = arms(), {}
    for slot in sorted({c[-1] for c in texts}):
        todo = {c: dict(draft=r["draft"], rewrite=r["rewrite"]) for c, r in texts.items() if c[-1] == slot}
        got = [reading(k, todo, workers) for k in (0, 1)]
        split = {c: todo[c] for c in todo if len({bool(g.get(c, {}).get("faithful")) for g in got}) == 2}
        got.append(reading(2, split, workers) if split else {})
        votes |= {c: [g.get(c) for g in got] for c in todo}
    (RUN / "votes.json").write_text(json.dumps(votes))
    save(RUN / "signal-texts.jsonl", [dict(code=c, text=r["rewrite"]) for c, r in texts.items()] + [dict(code=r["id"] + "~old", text=r["rewrite"]) for r in read(RUN / "items.jsonl")])


def report():
    texts, votes, before = arms(), json.loads((RUN / "votes.json").read_text()), {r["id"]: r for r in read(RUN / "items.jsonl")}
    path = RUN / "signal-scores.jsonl"
    seen = {r["code"]: r["pg41_logit"] for r in read(path)} if path.exists() else {}
    line = r1.cut(29)
    for arm in sorted({r["arm"] for r in texts.values()}):
        mine = [c for c, r in texts.items() if r["arm"] == arm]
        good = [c for c in mine if sum(bool(v and v["faithful"]) for v in votes[c]) >= 2]
        row = dict(texts=len(mine), faithful=len(good), copied=round(sum(overlap(texts[c]["rewrite"], texts[c]["draft"]) for c in mine) / len(mine), 3))
        if seen:
            row |= dict(above_cut=sum(seen[c] >= line for c in mine), both=sum(seen[c] >= line for c in good), signal=round(sum(seen[c] for c in mine) / len(mine), 2))
        if arm.startswith(("mend", "self")):
            row["kept_words"] = round(sum(overlap(texts[c]["rewrite"], before[texts[c]["id"]]["rewrite"]) for c in mine) / len(mine), 3)
            if seen:
                row["signal_before"] = round(sum(seen[texts[c]["id"] + "~old"] for c in mine) / len(mine), 2)
        print(arm, row)
    rows, said = exam(), {}
    for r in read(RUN / "judge.jsonl"):
        try:
            v = json.loads(re.search(r"\{.*\}", r["text"], re.S)[0])["a"]
            said.setdefault(r["id"], []).append(v if shaped(v) else None)
        except (TypeError, ValueError, KeyError):
            said.setdefault(r["id"], []).append(None)
    print("judge replies unusable", sum(v is None for x in said.values() for v in x), "of", sum(map(len, said.values())), "faithful by Astra", sum(r["keeps"] for r in rows.values()), "of", len(rows))
    for keeps in (True, False):
        mine = [x[0] for i, x in said.items() if rows[i]["keeps"] is keeps and x[0]]
        print("Astra says", "faithful" if keeps else "changed", dict(read=len(mine), inkling_agrees=sum(v["faithful"] is keeps for v in mine)))


def pack_scans():
    """Files for the owner: every fixed rewrite Astra calls faithful, mixed under neutral codes."""
    from race import cost

    folder, group = RUN / "upload", {r["id"]: r["group"] for r in read(RUN / "items.jsonl")}
    if folder.exists():
        raise SystemExit(f"{folder} exists; not overwriting")
    good = [r for r in read(RUN / "final.jsonl") if r["faithful"]]
    random.Random(21).shuffle(good)
    key = {f"f{n:02}": dict(id=r["id"], group=group[r["id"]], text=r["text"]) for n, r in enumerate(good, 1)}
    folder.mkdir()
    for c, r in key.items():
        (folder / f"{c}.txt").write_text(r["text"])
    (RUN / "key.json").write_text(json.dumps(key, indent=1))
    print("files", len(key), dict(Counter(r["group"] for r in key.values())), "estimated credits", sum(cost(r["text"]) for r in key.values()))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["run", "mend", "judge", "again", "pack", "report"])
    p.add_argument("--workers", type=int, default=16)
    p.add_argument("--env-file", type=Path)
    args = p.parse_args()
    {"run": lambda: sample(args.env_file), "mend": lambda: mend(args.workers), "judge": lambda: judge(args.workers), "again": lambda: again(args.workers), "pack": pack_scans, "report": report}[args.action]()
