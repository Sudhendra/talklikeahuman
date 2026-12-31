"""Race other humanizers on drafts this project has already used. Rents one GPU, and always gives it back.

raw, race, then judge (meaning, by Astra), pack (what the owner scans) and score. Rules: benchmarks/race/README.md."""

import argparse
import json
import math
import random
import socket
import subprocess
import time
from collections import Counter, defaultdict
from pathlib import Path

from talklikeahuman.core import read

SETS = (Path("data/native/train/drafts.jsonl"), Path("data/native/test2/drafts.jsonl"))
RUN = Path("runs/race")
GPU, PRICE = "NVIDIA RTX PRO 6000 Blackwell Server Edition", 2.69
IMAGE = "runpod/pytorch:1.0.3-cu1281-torch291-ubuntu2404"
MINUTES, DISK = 90, 200
FILES = ("ecohuman-1.jsonl", "humanizer-12b.jsonl", "smaug-12b.jsonl", "done.json", "log.txt")


def sh(*args, check=True, timeout=900):
    return subprocess.run(args, check=check, capture_output=True, text=True, timeout=timeout).stdout


def cost(text):
    return math.ceil(len(text.split()) * 1.02 / 100)


def raw():
    """The 40 untouched drafts of the first test, under neutral codes, for the owner to upload."""
    folder = RUN / "raw"
    if folder.exists():
        raise SystemExit(f"{folder} exists; not overwriting")
    drafts = read(SETS[0])
    random.Random(7).shuffle(drafts)
    (folder / "upload").mkdir(parents=True)
    key = {f"d{n:02}": d["id"] for n, d in enumerate(drafts, 1)}
    for c, d in zip(key, drafts, strict=True):
        (folder / "upload" / f"{c}.txt").write_text(d["draft"])
    (folder / "key.json").write_text(json.dumps(key, indent=1))
    print("files", len(key), "estimated credits", sum(cost(d["draft"]) for d in drafts))


def rent(gpus, places):
    """The first data center with a free card. Stock changes by the minute."""
    for place in places:
        r = subprocess.run([
            "runpodctl", "pod", "create", "--name", "race", "--image", IMAGE, "--gpu-id", GPU, "--gpu-count", str(gpus),
            "--container-disk-in-gb", str(DISK), "--min-cuda-version", "12.8", "--ports", "22/tcp", "--data-center-ids", place,
        ], capture_output=True, text=True, timeout=120)
        if r.returncode == 0:
            print("rented in", place, flush=True)
            return json.loads(r.stdout)["id"]
        print(place, (r.stderr or r.stdout).strip()[-160:], flush=True)
    raise RuntimeError("No free card in these data centers")


def address(pod, tries=36):
    for _ in range(tries):
        try:
            # "ssh info" can say a running machine is not ready, so read the address and knock on the port instead.
            info = json.loads(sh("runpodctl", "pod", "get", pod)).get("ssh") or {}
            if info.get("ip") and info.get("port"):
                with socket.create_connection((info["ip"], int(info["port"])), timeout=8):
                    return info["ip"], str(info["port"])
        except (subprocess.CalledProcessError, ValueError, OSError):
            pass
        time.sleep(10)
    raise RuntimeError("The machine never became reachable")


def race(gpus, minutes, places, pod=None, watch=False):
    """Only draft ids and texts leave this computer. The machine is deleted whatever happens."""
    if (RUN / "done.json").exists():
        raise SystemExit("The race has already been run")
    RUN.mkdir(parents=True, exist_ok=True)
    drafts = [dict(id=d["id"], draft=d["draft"]) for s in SETS for d in read(s)]
    (RUN / "drafts.jsonl").write_text("".join(json.dumps(d, ensure_ascii=False) + "\n" for d in drafts))
    start, pod = time.time(), pod or rent(gpus, places)
    print("rented", pod, flush=True)
    try:
        ip, port = address(pod)
        opts = ["-o", "StrictHostKeyChecking=accept-new", "-o", f"UserKnownHostsFile={RUN / 'known_hosts'}", "-o", "ConnectTimeout=15"]
        there = f"root@{ip}"
        for _ in range(20):
            if subprocess.run(["ssh", *opts, "-p", port, there, "mkdir -p /race"], capture_output=True).returncode == 0:
                break
            time.sleep(6)
        if not watch:
            sh("scp", *opts, "-P", port, "scripts/race_pod.py", "scripts/race_stop.sh", str(RUN / "drafts.jsonl"), f"{there}:/race/")
            # A second safeguard: the machine deletes itself if this computer goes to sleep.
            sh("ssh", *opts, "-p", port, there, f"nohup bash /race/race_stop.sh {minutes * 60} >/dev/null 2>&1 </dev/null &")
            go = (
                "cd /race; nohup sh -c '(test -x v/bin/python || python3 -m venv v) && v/bin/pip install -q uv "
                "&& v/bin/uv pip install -q --python v/bin/python vllm==0.35.0 hf_transfer "
                "&& HF_HUB_ENABLE_HF_TRANSFER=1 v/bin/python race_pod.py || echo {} > done.json' > log.txt 2>&1 </dev/null &"
            )
            sh("ssh", *opts, "-p", port, there, go)
        while time.time() - start < minutes * 60:
            time.sleep(20)
            for f in FILES:
                subprocess.run(["scp", "-q", *opts, "-P", port, f"{there}:/race/{f}", str(RUN / f)], capture_output=True)
            have = [f for f in FILES[:3] if (RUN / f).exists()]
            print(round((time.time() - start) / 60, 1), "min", have, flush=True)
            if (RUN / "done.json").exists():
                break
    finally:
        sh("runpodctl", "pod", "delete", pod, check=False)
        try:
            gone = all(p.get("id") != pod for p in json.loads(sh("runpodctl", "pod", "list")))
        except (subprocess.CalledProcessError, ValueError):
            gone = False
        spent = (time.time() - start) / 3600 * PRICE * gpus
        print("machine deleted" if gone else f"CHECK AND DELETE BY HAND: {pod}", f"about ${spent:.2f}", flush=True)


def entries():
    """Every contender's one rewrite of each draft. Ours were written before this race and come from the first-pass copy."""
    ours = [r for f, arm in (("runs/native-first", "epoch1"), ("runs/native-tight", "first")) for r in read(Path(f) / "samples.jsonl") if r["condition"] == arm]
    rows = [dict(r, condition="ours") for r in ours] + [r for f in FILES[:3] for r in read(RUN / f)]
    ids = {d["id"] for s in SETS for d in read(s)}
    for arm, n in Counter(r["condition"] for r in rows).items():
        if n != len(ids) or {r["id"] for r in rows if r["condition"] == arm} != ids:
            raise ValueError(f"{arm} does not have one rewrite per draft")
    return rows


def judge(workers=12):
    """Three readings by Astra of all contenders, mixed. No request holds two rewrites of the same draft."""
    from native_judge import JUDGE, REPEATS, shaped
    from native_pairs import ask, pack, run
    from native_tighten import guard

    source = {d["id"]: d["draft"] for s in SETS for d in read(s)}
    rows = sorted((r for r in entries() if r["status"] == "ok"), key=lambda r: (r["id"], r["condition"]))
    random.Random(99).shuffle(rows)
    key = {f"x{n:03}": dict(arm=r["condition"], id=r["id"], text=r["text"]) for n, r in enumerate(rows, 1)}
    jobs = []
    for k in range(REPEATS):
        batches = []
        for c in random.Random(k).sample(sorted(key), len(key)):
            home = next((b for b in batches if len(b) < 4 and all(key[o]["id"] != key[c]["id"] for o in b)), None)
            home.append(c) if home else batches.append([c])
        for b in batches:
            items = {c: dict(draft=source[key[c]["id"]], rewrite=key[c]["text"]) for c in b}
            jobs.append(lambda b=b, k=k, items=items: (k, ask("codex", f"race{k}", pack(JUDGE, items), b, shaped)))
    guard()
    out = {c: [None] * REPEATS for c in key}
    for k, reply in run(jobs, workers):
        for c, v in (reply or {}).items():
            out[c][k] = v
    (RUN / "key.json").write_text(json.dumps(key, indent=1))
    (RUN / "judge.json").write_text(json.dumps(out, indent=1))
    guard()
    print("missing readings", sum(v is None for r in out.values() for v in r))


def kept():
    """Codes of rewrites that kept the meaning, by two votes of three."""
    from native_judge import points

    key, votes = (json.loads((RUN / f).read_text()) for f in ("key.json", "judge.json"))
    return key, {c for c in key if points(votes[c])[0] >= 2}


def pack_scans():
    """Files for the owner: faithful rewrites of the first 40 drafts, all contenders mixed. The rest cannot win."""
    folder = RUN / "upload"
    if folder.exists():
        raise SystemExit(f"{folder} exists; not overwriting")
    key, good = kept()
    first = {d["id"] for d in read(SETS[0])}
    print("kept meaning, of 80:", dict(Counter(key[c]["arm"] for c in good)))
    folder.mkdir()
    mine = [c for c in sorted(good) if key[c]["id"] in first]
    for c in mine:
        (folder / f"{c}.txt").write_text(key[c]["text"])
    print("files", len(mine), dict(Counter(key[c]["arm"] for c in mine)), "estimated credits", sum(cost(key[c]["text"]) for c in mine))


def score():
    """Wins of each contender on the first 40 drafts. percent.json holds what the owner's reports say; only 100 is a win."""
    key, good = kept()
    percent = json.loads((RUN / "percent.json").read_text())
    first = sorted(d["id"] for d in read(SETS[0]))
    scanned = {c for c in good if key[c]["id"] in first}
    if set(percent) != scanned:
        raise SystemExit("Every faithful rewrite of the first 40 drafts needs a scan")
    won = defaultdict(set)
    for c in scanned:
        if percent[c] == 100:
            won[key[c]["arm"]].add(key[c]["id"])
    for arm in ("ours", *(f[:-6] for f in FILES[:3])):
        print(arm, dict(faithful=sum(key[c]["arm"] == arm for c in scanned), wins=len(won[arm]), only_ours=len(won["ours"] - won[arm]), only_theirs=len(won[arm] - won["ours"])))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["raw", "race", "judge", "pack", "score"])
    p.add_argument("--gpus", type=int, default=1)
    p.add_argument("--places", nargs="+", default=["US-NC-2", "US-NC-3", "US-NE-1", "EUR-IS-1", "EU-RO-1"], help="RunPod data centers to try in turn")
    p.add_argument("--pod", help="use this machine, already rented, and delete it at the end")
    p.add_argument("--watch", action="store_true", help="with --pod: the race is already running there, only collect it")
    p.add_argument("--minutes", type=int, default=MINUTES)
    args = p.parse_args()
    dict(raw=raw, race=lambda: race(args.gpus, args.minutes, args.places, args.pod, args.watch), judge=judge, pack=pack_scans, score=score)[args.action]()
