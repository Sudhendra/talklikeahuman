"""Round 1 of learning from passes: new hard drafts, eight rewrites each, one light pass on those that pass. Rules: benchmarks/native/round1.md."""

import argparse
import csv
import json
import random
import subprocess
from collections import Counter, defaultdict, deque
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

import human_signal
import meaning
import native_drafts
import native_hard
import native_prefer
import native_train
from native_hard import BRIEF, GENRES, TESTS, topic
from native_judge import points
from native_pairs import ask, chunks, overlap
from native_tighten import guard
from talklikeahuman.core import REWRITE, digest, read, save
from talklikeahuman.data import instruction
from talklikeahuman.eval import grams, original30

OUT, RUN, PLAN = Path("data/native/round1"), Path("runs/round1"), Path("benchmarks/native/round1.json")
EACH, HELD, VERSIONS, COPY = 100, 6, 8, 0.25
TOPS, ENOUGH, FLOOR, PER_DRAFT, SHARE = (29, 45), 150, 100, 2, 0.15
TRAIN = dict(rank=64, alpha=64, batch=16, lr=[5e-5, 5e-6], passes=1, seed=7, start="epoch1", humans_per_pass=0.5)
CHECK = dict(temperature=1.0, seeds=1, passes=1, inflight=60)
# Five requests per kind. Each leans on another corner of life, so they do not all bring the same ideas.
LENSES = (
    "home, family, neighbours, food and money",
    "work, trades, farms, factories, shops and offices",
    "schools, clubs, sport, hobbies, faith groups and volunteering",
    "travel, transport, streets, weather, animals, plants and the outdoors",
    "health, ageing, tools, machines, language, history, arts and crafts",
)


def briefs(workers):
    """Ask for more than needed, then drop anything near a test brief, an earlier hard brief or an earlier pick."""
    jobs = [(g, k) for k in range(len(LENSES)) for g in GENRES]

    def one(job):
        g, k = job
        prompt = BRIEF + f"Draw the subjects from this side of life: {LENSES[k]}.\n\n" + json.dumps({g: dict(kind=GENRES[g], tasks=35)})
        return g, (ask("codex", f"round1brief{k}", prompt, [g], lambda v: isinstance(v, list) and len(v) >= 20) or {g: []})[g]

    with ThreadPoolExecutor(workers) as pool:
        replies = list(pool.map(one, jobs))
    tests = [topic(r["brief"]) for f in TESTS for r in csv.DictReader(f.open(), delimiter="\t")]
    seen = [topic(r["brief"]) for r in read(native_hard.OUT / "drafts.jsonl")]
    fine, dropped = {g: [[] for _ in LENSES] for g in GENRES}, 0
    for n, (g, tasks) in enumerate(replies):
        for text in tasks:
            t = topic(text)
            if any(len(t & x) >= 3 for x in tests) or any(len(t & x) >= 5 for x in seen):
                dropped += 1
            else:
                seen.append(t)
                fine[g][n // len(GENRES)].append(text.strip())
    rows = []
    for g, by_lens in fine.items():
        # Take turns between the lenses, so none is cut off by the limit.
        turns = [x[i] for i in range(max(map(len, by_lens))) for x in by_lens if len(x) > i][:EACH]
        rows += [dict(genre=g, brief=b) for b in turns]
    rows = [dict(id=f"j{n:04}", **r) for n, r in enumerate(rows)]
    print("briefs", len(rows), "dropped", dropped, dict(Counter(r["genre"] for r in rows)), flush=True)
    return rows


def drafts(workers):
    OUT.mkdir(parents=True, exist_ok=True)
    guard()
    if not (OUT / "briefs.jsonl").exists():
        save(OUT / "briefs.jsonl", briefs(workers))
    rows = read(OUT / "briefs.jsonl")
    native_drafts.OUT = native_hard.OUT = OUT
    # Different kinds in a request, as in the tests.
    order = sorted(rows, key=lambda r: (int(r["id"][1:]) % EACH, r["id"]))
    parts, texts = chunks([(r["id"], r["brief"] + " " + native_drafts.RULE) for r in order], 5), {}

    def one(i):
        try:
            return native_hard.write(i, parts[i])
        except (SystemExit, OSError, subprocess.SubprocessError) as e:
            print("part", i, "failed", type(e).__name__, flush=True)  # rerun to try it again
            return {}

    for some in chunks(range(len(parts)), 50):
        guard()
        with ThreadPoolExecutor(workers) as pool:
            for got in pool.map(one, some):
                texts.update({k: v.strip() for k, v in got.items()})
        print("written", len(texts), flush=True)
    held = [r["draft"] for f in ("train", "test2") for r in read(Path(f"data/native/{f}/drafts.jsonl"))] + [r["draft"] for r in original30()]
    tests = set().union(*map(grams, held))
    out = [dict(r, draft=texts[r["id"]]) for r in rows if r["id"] in texts and len(grams(texts[r["id"]]) & tests) <= 3]
    rng, test = random.Random(1), set()
    for g in GENRES:
        test |= set(rng.sample([r["id"] for r in out if r["genre"] == g], HELD))
    save(OUT / "drafts.jsonl", [dict(r, held=r["id"] in test) for r in out])
    n = sorted(len(r["draft"].split()) for r in out)
    print("drafts", len(out), "of", len(rows), "held out", len(test), "words", n[0], n[len(n) // 2], n[-1])
    guard()


def write(env):
    """Eight rewrites of every training draft from our best copy. Saved every 40 drafts; a rerun only adds what is missing."""
    from talklikeahuman.train.account import key

    done = {r["id"] for r in rewrites().values()}
    todo = [r for r in read(OUT / "drafts.jsonl") if not r["held"] and r["id"] not in done]
    spec = dict(temperature=1.0, seeds=VERSIONS, passes=1, inflight=96)
    RUN.mkdir(parents=True, exist_ok=True)
    native_train.train(key(env), RUN / f"write{len(list(RUN.glob('write*')))}", "epoch1", [(part, spec) for part in chunks(todo, 40)])


def rewrites():
    return {f"{r['id']}~{r['seed'] // 1000}": r for f in sorted(RUN.glob("write*/samples.jsonl")) for r in read(f) if r["status"] == "ok"}


@contextmanager
def free_run(env, out):
    """A free Fireworks run with our usual checks, and a function that saves the current copy and samples it."""
    import fireworks.training.sdk as sdk
    import httpx

    from hip import sample
    from talklikeahuman.train.account import BASE, confirm_run, inspect_account, key
    from talklikeahuman.train.codec import Codec
    from talklikeahuman.train.engine import Loop, session

    token, codec = key(env), Codec()
    out.mkdir(parents=True)
    with session(sdk, token, inspect_account(token), datetime.now(timezone.utc).date(), rank=64, alpha=64) as (service, trainer), httpx.Client(
        base_url="https://api.fireworks.ai/v1/", headers={"Authorization": "Bearer " + token}, timeout=20, trust_env=False
    ) as client:
        loop = Loop(trainer, sdk, out)
        loop.log("session", tier="free", model=BASE, run=trainer.run_id)

        def active():
            return confirm_run(client, service.training_session_name, trainer.run_id)

        active()

        def sampler(name):
            _, snapshot = loop.save(name)
            if not snapshot.startswith(f"{active()}/{trainer.run_id}/"):
                raise RuntimeError("Sampler snapshot outside this run")
            got = service.create_sampling_client(model_path=snapshot, training_client=trainer)
            if got.deployment_sampler.model != f"{service.training_session_name}/checkpoints/{snapshot}":
                raise RuntimeError("Unexpected sampler route")
            return got

        def rewrite(name, rows, spec):
            sample(sampler(name), sdk, codec, active, rows, dict(spec, name=name), out, loop.log)

        loop.sampler, loop.active = sampler, active

        yield codec, trainer, loop, rewrite


def meaning_bar(share=0.9):
    """The trained judge's saved copy, and the score that keeps this share of the good rewrites on its development drafts. None if it failed."""
    out = Path("runs/meaning")
    result = meaning.report(out)
    if not result["passed"]:
        return None
    rows, name = {r["id"]: r for r in read(meaning.ROWS)}, result["checkpoint"]
    got = json.loads((out / f"scores-{name}.json").read_text())
    fine = sorted((v for i, v in got.items() if rows[i]["set"] == "dev" and rows[i]["keeps"]), reverse=True)
    (path,) = [e["path"] for e in map(json.loads, (out / "events.jsonl").open()) if e["event"] == "state" and e["name"] == name]
    return path, fine[int(len(fine) * share + 0.999999) - 1]


def judge(env):
    """The trained judge scores every rewrite that is fresh enough."""
    from talklikeahuman.train.codec import batches
    from talklikeahuman.train.engine import scores

    found = meaning_bar()
    if not found:
        return print("The trained judge failed its test, so it is not used")
    source, items = sources(), fresh()
    with free_run(env, RUN / "judge") as (codec, trainer, loop, _):
        trainer.load_state(found[0]).result()
        coded = [(c, codec.encode([dict(role="user", content=meaning.ASK.format(draft=source[r["id"]], rewrite=r["text"])), dict(role="assistant", content="yes")])) for c, r in items.items()]
        got = {}
        for part in chunks(list(batches(coded, 64, lambda x: len(x[1].ids), 0)), 12):
            sent = [(b, trainer.forward(loop.datums([x for _, x in b]), "cross_entropy")) for b in part]
            for b, f in sent:
                got |= dict(zip([c for c, _ in b], scores(f.result(), [x for _, x in b]), strict=True))
            loop.log("judged", count=len(got), of=len(coded))
    (RUN / "judge.json").write_text(json.dumps(dict(bar=found[1], scores=got)))


def sources():
    return {r["id"]: r["draft"] for r in read(OUT / "drafts.jsonl")}


def fresh():
    source = sources()
    return {c: r for c, r in rewrites().items() if overlap(r["text"], source[r["id"]]) <= COPY}


def kept_by_judge():
    items = fresh()
    if not (RUN / "judge.json").exists():
        return items
    saved = json.loads((RUN / "judge.json").read_text())
    return {c: r for c, r in items.items() if saved["scores"][c] >= saved["bar"]}


def signal():
    """EcoSlop reads what is left, on this Mac."""
    items = kept_by_judge()
    save(RUN / "signal-texts.jsonl", [dict(code=c, text=r["text"]) for c, r in items.items()])
    print("versions", len(rewrites()), "fresh", len(fresh()), "left for EcoSlop", len(items), flush=True)


def cut(top):
    """EcoSlop's score of the lowest among its top texts of the 89 Pangram labelled."""
    known = {r["code"]: r["pg41_logit"] for r in read(human_signal.SCORES)}
    return sorted((known[r["code"]] for r in read(human_signal.TEXTS) if r["group"] == human_signal.MAIN), reverse=True)[top - 1]


def balance(rows):
    """At most two per draft, then the largest set in which no kind has more than its share. EcoSlop's favourites stay."""
    by_draft, by_kind = defaultdict(list), defaultdict(list)
    for r in sorted(rows, key=lambda r: (-r["signal"], r["code"])):
        if len(by_draft[r["id"]]) < PER_DRAFT:
            by_draft[r["id"]].append(r)
            by_kind[r["genre"]].append(r)
    for most in range(max(map(len, by_kind.values()), default=0), 0, -1):
        got = [r for v in by_kind.values() for r in v[:most]]
        if max(sum(r["genre"] == g for r in got) for g in by_kind) <= SHARE * len(got):
            return got
    return []


def choose(workers):
    """Astra reads twice what the free checks let through. The EcoSlop cut drops once if too few pass."""
    items, info = kept_by_judge(), {r["id"]: r for r in read(OUT / "drafts.jsonl")}
    seen = {r["code"]: r["pg41_logit"] for r in read(RUN / "signal-scores.jsonl")}
    if set(seen) != set(items):
        raise SystemExit("EcoSlop has not read every rewrite that is left")
    for top in TOPS:
        some = {c: dict(draft=info[r["id"]]["draft"], rewrite=r["text"]) for c, r in items.items() if seen[c] >= cut(top)}
        print("EcoSlop cut", round(cut(top), 3), "lets through", len(some), flush=True)
        first = native_prefer.reading(0, some, workers)
        again = native_prefer.reading(1, {c: some[c] for c, v in first.items() if v["faithful"]}, workers)
        good = [dict(code=c, id=items[c]["id"], genre=info[items[c]["id"]]["genre"], draft=info[items[c]["id"]]["draft"], text=items[c]["text"], signal=seen[c]) for c, v in again.items() if v["faithful"]]
        picks = balance(good)
        print(f"read {len(first)}, faithful once {sum(v['faithful'] for v in first.values())}, twice {len(good)}, after balance {len(picks)}", dict(Counter(r["genre"] for r in picks)), flush=True)
        if len(picks) >= ENOUGH:
            break
    save(RUN / "good.jsonl", good)
    save(OUT / "picks.jsonl", picks)
    if len(picks) < FLOOR:
        raise SystemExit("Too few passes: no training")


def lessons():
    """The passes, the hard rewrites Pangram already labelled Human, and one human-written target for every two of those."""
    rows = [dict(kind="pass", draft=r["draft"], text=r["text"]) for r in read(OUT / "picks.jsonl")]
    old = {r["id"]: r["draft"] for r in read(Path("data/native/hard/drafts.jsonl"))}
    rows += [dict(kind="labelled", draft=old[r["id"]], text=r["text"]) for r in read(human_signal.TEXTS) if r["group"] == human_signal.MAIN and r["human"]]
    pairs = [r for r in read(Path("data/native/tight/sft.jsonl")) if r["split"] == "train"]
    pairs = random.Random(TRAIN["seed"]).sample(pairs, min(len(pairs), round(TRAIN["humans_per_pass"] * len(rows))))
    return rows + [dict(kind="human", draft=r["ai"], text=r["human"]) for r in pairs]


def load():
    from talklikeahuman.train.codec import Codec, batches

    codec, rows, held = Codec(), lessons(), [r for r in read(OUT / "drafts.jsonl") if r["held"]]
    if {r["draft"] for r in rows} & {r["draft"] for r in held}:
        raise ValueError("A held-out draft is in the training rows")
    coded = [codec.encode(instruction(r["draft"]) + [dict(role="assistant", content=r["text"])]) for r in rows]
    steps = list(batches(coded, TRAIN["batch"], lambda x: len(x.ids), TRAIN["seed"]))
    return steps, held, dict(rows=digest(rows), kinds=dict(Counter(r["kind"] for r in rows)), steps=len(steps), train=TRAIN, instruction=digest(REWRITE), held=digest(held), check=CHECK)


def prepare():
    PLAN.write_text(json.dumps(load()[2], indent=2) + "\n")
    print(PLAN.read_text())


def train(env):
    """One light pass from our best copy. Both copies rewrite the held-out drafts in the same run."""
    from talklikeahuman.train.codec import cosine_lr

    steps, held, plan = load()
    if plan != json.loads(PLAN.read_text()):
        raise ValueError("Plan drift")
    with free_run(env, RUN / "train") as (_, trainer, loop, rewrite):
        path, _ = native_train.saved(TRAIN["start"])
        trainer.load_state(path).result()
        loop.log("loaded", source=TRAIN["start"], plan=digest(plan))
        rewrite("before", held, CHECK)
        trainer.load_state(path).result()
        pending = deque()

        def drain(keep):
            while len(pending) > keep:
                n, tokens, rate, back, move = pending.popleft()
                loss = back.result()
                move.result()
                loop.log("sft", step=n, of=len(steps), lr=rate, response_tokens=tokens, metrics={k: v for k, v in (getattr(loss, "metrics", None) or {}).items() if isinstance(v, (int, float))})

        for n, batch in enumerate(steps, 1):
            rate = cosine_lr(n, len(steps), *TRAIN["lr"], max(1, round(0.05 * len(steps))))
            back = trainer.forward_backward(loop.datums(batch), "cross_entropy")
            pending.append((n, sum(x.response for x in batch), rate, back, loop.submit_step(rate)))
            drain(8)
        drain(0)
        rewrite("round1", held, CHECK)


def check(workers):
    """Astra reads each held-out rewrite three times. Which copy wrote it is hidden behind a random slot."""
    source, rows, rng = sources(), read(RUN / "train/samples.jsonl"), random.Random(5)
    flip = {i: rng.random() < 0.5 for i in sorted({r["id"] for r in rows})}
    code = {(r["condition"], r["id"]): f"{r['id']}~{int((r['condition'] == 'round1') != flip[r['id']])}" for r in rows}
    items = {code[r["condition"], r["id"]]: dict(draft=source[r["id"]], rewrite=r["text"]) for r in rows if r["status"] == "ok"}
    readings = [native_prefer.reading(k, items, workers) for k in range(3)]
    votes = {c: points([r.get(c) for r in readings])[0] for c in items}
    seen, line = {r["code"]: r["pg41_logit"] for r in read(RUN / "check-scores.jsonl")}, cut(TOPS[0])
    out = {}
    for arm in ("before", "round1"):
        mine = {r["id"]: code[arm, r["id"]] for r in rows if r["condition"] == arm and r["status"] == "ok"}
        faithful, likely = {i for i, c in mine.items() if votes[c] >= 2}, {i for i, c in mine.items() if seen[f"{arm}~{i}"] >= line}
        out[arm] = dict(rewrites=len(mine), faithful=len(faithful), above_cut=len(likely), both=len(faithful & likely), ids=sorted(faithful & likely))
        out[arm]["copied"] = round(sum(overlap(items[c]["rewrite"], source[i]) for i, c in mine.items()) / max(1, len(mine)), 3)
    out["better"] = out["round1"]["both"] > out["before"]["both"] and out["round1"]["faithful"] >= out["before"]["faithful"]
    (RUN / "check.json").write_text(json.dumps(dict(out, votes=votes), indent=1))
    print(json.dumps(out, indent=1))


def check_texts():
    save(RUN / "check-texts.jsonl", [dict(code=f"{r['condition']}~{r['id']}", text=r["text"]) for r in read(RUN / "train/samples.jsonl") if r["status"] == "ok"])


def pack():
    """Files for the owner: the faithful held-out rewrites of both copies, mixed under neutral codes. The rest cannot win."""
    from race import cost

    folder, votes = RUN / "upload", json.loads((RUN / "check.json").read_text())["votes"]
    if folder.exists():
        raise SystemExit(f"{folder} exists; not overwriting")
    rng, rows = random.Random(5), read(RUN / "train/samples.jsonl")
    flip = {i: rng.random() < 0.5 for i in sorted({r["id"] for r in rows})}  # the slots check() used
    good = [r for r in rows if r["status"] == "ok" and votes[f"{r['id']}~{int((r['condition'] == 'round1') != flip[r['id']])}"] >= 2]
    random.Random(11).shuffle(good)
    key = {f"y{n:02}": dict(arm=r["condition"], id=r["id"], text=r["text"]) for n, r in enumerate(good, 1)}
    folder.mkdir()
    for c, r in key.items():
        (folder / f"{c}.txt").write_text(r["text"])
    (RUN / "key.json").write_text(json.dumps(key, indent=1))
    print("files", len(key), dict(Counter(r["arm"] for r in key.values())), "estimated credits", sum(cost(r["text"]) for r in key.values()))


def wins():
    """percent.json holds what the owner's reports say, by code; only 100 is a win."""
    key, percent = (json.loads((RUN / f).read_text()) for f in ("key.json", "percent.json"))
    if set(percent) != set(key):
        raise SystemExit("Every file needs a scan")
    won = {arm: {r["id"] for c, r in key.items() if r["arm"] == arm and percent[c] == 100} for arm in ("before", "round1")}
    print({arm: len(x) for arm, x in won.items()}, "only new", len(won["round1"] - won["before"]), "only old", len(won["before"] - won["round1"]))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["drafts", "write", "judge", "signal", "choose", "prepare", "train", "check-texts", "check", "pack", "wins"])
    p.add_argument("--workers", type=int, default=16)
    p.add_argument("--env-file", type=Path)
    args = p.parse_args()
    {
        "drafts": lambda: drafts(args.workers), "write": lambda: write(args.env_file), "judge": lambda: judge(args.env_file), "signal": signal,
        "choose": lambda: choose(args.workers), "prepare": prepare, "train": lambda: train(args.env_file), "check-texts": check_texts, "check": lambda: check(args.workers), "pack": pack, "wins": wins,
    }[args.action]()
