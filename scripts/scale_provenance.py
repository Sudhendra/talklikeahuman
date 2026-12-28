"""Fetch public answer metadata, keeping the frozen source records intact."""

import json
import subprocess
import time
from datetime import datetime, timezone
from collections import Counter
from run_scale import frozen, ROOT
from talklikeahuman.core import save, read
from select_scale import SITES


def date(t):
    return datetime.fromtimestamp(t, timezone.utc).isoformat() if t else None


def fetch(site, rows):
    path = ROOT / f"{site}-metadata.jsonl"
    if path.exists():
        return read(path)
    ids = {int(x["answer_url"].split("/")[-1]): x for x in rows}
    url = (
        "https://api.stackexchange.com/2.3/answers/"
        + ";".join(map(str, sorted(ids)))
        + "?site="
        + site
        + "&pagesize=100"
    )
    response = json.loads(
        subprocess.check_output(
            ["curl", "--max-time", "30", "--compressed", "-fsS", url]
        )
    )
    if response.get("has_more") or not response["items"]:
        raise ValueError(site)
    found = {a["answer_id"]: a for a in response["items"]}
    data = []
    for n, x in ids.items():
        a = found.get(n, {})
        owner = a.get("owner", {})
        data.append(
            dict(
                id=x["id"],
                answer=x["answer_url"],
                created=date(a.get("creation_date")),
                edited=date(a.get("last_edit_date")),
                current_license=a.get("content_license"),
                account=owner.get("account_id"),
                profile_matches=owner.get("user_id")
                == int(x["author_profile"].split("/")[-1]),
                timeline=f"https://{site}.stackexchange.com/posts/{n}/timeline",
            )
        )
    save(path, data)
    time.sleep(max(1, response.get("backoff", 0)))
    return data


def main():
    sources = frozen() + frozen("holdout")
    records = [
        x
        for site in SITES
        for x in fetch(site, [r for r in sources if r["domain"] == site])
    ]
    users = Counter(x["account"] for x in records if x["account"])
    print(
        len(records),
        Counter(x["current_license"] for x in records),
        Counter(str(x["created"])[:4] for x in records),
    )
    print(
        "Unknown accounts",
        sum(not x["account"] for x in records),
        "profile mismatch",
        sum(not x["profile_matches"] for x in records),
    )
    print(
        "Repeated accounts",
        [
            [x["id"] for x in records if x["account"] == k]
            for k, v in users.items()
            if v > 1
        ],
    )
    save(ROOT / "provenance.jsonl", records)


if __name__ == "__main__":
    main()
