"""Read-only account checks, adapted from infer-climb's fireworks_smoke."""

import os
import re
import time
from collections import Counter
from pathlib import Path

BASE = "accounts/fireworks/models/inkling-2-small"
URL = "https://api.fireworks.ai/training/v1/serverless"


def key(env_file=None):
    if env_file:
        # Read only the named setting. Never execute a sibling project's shell file.
        match = re.search(
            r"(?m)^\s*(?:export +)?FIREWORKS_API_KEY\s*=\s*(\S+)",
            Path(env_file).read_text(),
        )
        token = match[1].strip("'\"") if match else None
    else:
        token = os.getenv("FIREWORKS_API_KEY")
    if not token:
        raise ValueError("Set FIREWORKS_API_KEY or pass --env-file")
    return token


def pages(client, path, kind):
    params = {"pageSize": 100}
    seen = set()
    while True:
        r = client.get(path + "/" + kind, params=params)
        if not r.is_success:
            raise RuntimeError(f"{kind}: HTTP {r.status_code}")
        b = r.json()
        yield from b[kind]
        next_token = b.get("nextPageToken")
        if not next_token:
            break
        if next_token in seen:
            raise ValueError("repeated page")
        seen.add(next_token)
        params["pageToken"] = next_token


def inspect_account(token):
    import httpx

    with httpx.Client(
        base_url="https://api.fireworks.ai/v1/",
        headers={"Authorization": "Bearer " + token},
        timeout=20,
        trust_env=False,
    ) as c:
        reply = c.get("accounts")
        if not reply.is_success:
            raise RuntimeError(f"accounts: HTTP {reply.status_code}")
        data = reply.json()
        if len(data["accounts"]) != 1 or data.get("nextPageToken"):
            raise ValueError("Expected a single account")
        acc = data["accounts"][0]
        path = acc["name"]
        if not re.fullmatch("accounts/[a-z0-9-]+", path):
            raise ValueError("Invalid account path")
        quotas = {
            q["name"].split("/")[-1]: dict(used=int(q["usage"]), limit=int(q["value"]))
            for q in pages(c, path, "quotas")
            if "serverless" in q["name"].lower() or "training" in q["name"].lower()
        }
        sessions = list(pages(c, path, "trainingSessions"))
        return dict(
            state=acc["state"],
            quotas=quotas,
            session_counts=dict(Counter(s["state"] for s in sessions)),
            inkling_sessions=dict(
                Counter(s["state"] for s in sessions if s.get("baseModel") == BASE)
            ),
        )


def confirm_run(client, session_name, run_id):
    """Retry only reads. Never retry an expired, paid or mismatched run."""
    for delay in (1, 2, None):
        try:
            return _active_run(client, session_name, run_id)
        except Exception as exc:
            if delay is None or isinstance(exc, RuntimeError):
                raise
            import httpx

            transient = isinstance(exc, httpx.TransportError) or (
                isinstance(exc, httpx.HTTPStatusError)
                and exc.response.status_code in {429, 500, 502, 503, 504}
            )
            if not transient:
                raise
            time.sleep(delay)


def _active_run(client, session_name, run_id):
    """Fail closed if the current checkpoint would no longer be a free rollout."""
    m = re.fullmatch(
        r"accounts/([a-z0-9-]+)/trainingSessions/(ts-[a-z0-9-]+)", session_name or ""
    )
    if not m or not re.fullmatch(r"run-[a-z0-9-]+", run_id or ""):
        raise RuntimeError("Missing serverless training identity")
    account, sid = m.groups()
    name = f"accounts/{account}/trainingRuns/{run_id}"
    run = client.get(name).raise_for_status().json()
    session = client.get(session_name).raise_for_status().json()
    if (
        run.get("name") != name
        or run.get("sourceTrainingSessionId") != sid
        or session.get("name") != session_name
        or run.get("trainingTier") != "free"
        or run.get("baseModel") != BASE
        or any(
            x.get("state") not in {"ACTIVE", "RUNNING", "READY"} for x in (session, run)
        )
    ):
        raise RuntimeError(
            f"Unverified active free run (session={session.get('state')}, run={run.get('state')}, tier={run.get('trainingTier')}, base={run.get('baseModel') == BASE}, linked={run.get('sourceTrainingSessionId') == sid})"
        )
    return account


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser()
    p.add_argument("--env-file")
    print(inspect_account(key(p.parse_args().env_file)))
