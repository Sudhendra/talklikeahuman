"""Race other humanizers on drafts this project has already used. Rents one GPU, and always gives it back."""

import argparse
import json
import math
import random
import subprocess
import time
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


def rent(gpus):
    pod = json.loads(sh(
        "runpodctl", "pod", "create", "--name", "race", "--image", IMAGE, "--gpu-id", GPU, "--gpu-count", str(gpus),
        "--container-disk-in-gb", str(DISK), "--min-cuda-version", "12.8", "--ports", "22/tcp",
    ))
    return pod["id"]


def address(pod, tries=60):
    for _ in range(tries):
        try:
            info = json.loads(sh("runpodctl", "ssh", "info", pod))
            if info.get("ip") and info.get("port"):
                return info["ip"], str(info["port"])
        except (subprocess.CalledProcessError, ValueError):
            pass
        time.sleep(10)
    raise RuntimeError("The machine never became reachable")


def race(gpus, minutes):
    """Only draft ids and texts leave this computer. The machine is deleted whatever happens."""
    if (RUN / "done.json").exists():
        raise SystemExit("The race has already been run")
    RUN.mkdir(parents=True, exist_ok=True)
    drafts = [dict(id=d["id"], draft=d["draft"]) for s in SETS for d in read(s)]
    (RUN / "drafts.jsonl").write_text("".join(json.dumps(d, ensure_ascii=False) + "\n" for d in drafts))
    start, pod = time.time(), rent(gpus)
    print("rented", pod, flush=True)
    try:
        ip, port = address(pod)
        opts = ["-o", "StrictHostKeyChecking=accept-new", "-o", f"UserKnownHostsFile={RUN / 'known_hosts'}", "-o", "ConnectTimeout=15"]
        there = f"root@{ip}"
        for _ in range(20):
            if subprocess.run(["ssh", *opts, "-p", port, there, "mkdir -p /race"], capture_output=True).returncode == 0:
                break
            time.sleep(6)
        sh("scp", *opts, "-P", port, "scripts/race_pod.py", str(RUN / "drafts.jsonl"), f"{there}:/race/")
        # A second safeguard: the machine deletes itself if this computer goes to sleep.
        go = (
            f"cd /race && (nohup sh -c 'sleep {minutes * 60}; runpodctl pod delete $RUNPOD_POD_ID || runpodctl remove pod $RUNPOD_POD_ID' >/dev/null 2>&1 &) ; "
            "nohup sh -c 'pip install -q uv && uv venv -q --python 3.12 v && uv pip install -q --python v/bin/python vllm==0.35.0 hf_transfer "
            "&& HF_HUB_ENABLE_HF_TRANSFER=1 v/bin/python race_pod.py || echo {} > done.json' > log.txt 2>&1 &"
        )
        sh("ssh", *opts, "-p", port, there, f"export $(tr '\\0' '\\n' < /proc/1/environ | grep '^RUNPOD_' | xargs); {go}")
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


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["raw", "race"])
    p.add_argument("--gpus", type=int, default=1)
    p.add_argument("--minutes", type=int, default=MINUTES)
    args = p.parse_args()
    raw() if args.action == "raw" else race(args.gpus, args.minutes)
