"""One CI-only fixture batch. Emit allowlisted aggregate observations only."""

import json
import os
import re
import sys
import time

from p07a_capture import deploy, k

PLAN = [
    ("elm", 1, "binding"),
    ("fir", 2, "config"),
    ("pine", 1, "placement"),
    ("oak", 2, "image"),
    ("ash", 1, "cpu"),
    ("teak", 1, "memory"),
    ("lime", 1, "path"),
    ("yew", 1, "port"),
    ("beech", 1, None),
]


def observe(name):
    items = json.loads(k("get", "pods", "-l", "app=" + name, "-o", "json"))["items"]
    rows = []
    for p in items:
        status = p.get("status", {})
        cs = status.get("containerStatuses", [])
        reasons = [c.get("state", {}).get("waiting", {}).get("reason", "") for c in cs]
        rows.append(
            [status.get("phase"), sum(c["ready"] for c in cs), len(cs), reasons]
        )
    return sorted(rows, key=str)


def collect(blocked):
    pending = {name: (n, f) for name, n, f in PLAN}
    deadline = time.monotonic() + 100
    while pending and time.monotonic() < deadline:
        for name, (count, f) in list(pending.items()):
            rows = observe(name)
            healthy = sum(r[0] == "Running" and r[1] == r[2] > 0 for r in rows)
            if healthy != count or len(rows) != count + int(bool(blocked and f)):
                continue
            if blocked and f:
                events = json.loads(k("get", "events", "-o", "json"))["items"]
                tags = sorted(
                    {
                        tag
                        for event in events
                        if event["involvedObject"]["name"].startswith(name + "-")
                        for tag in [
                            "Insufficient cpu",
                            "Insufficient memory",
                            "node affinity",
                            "secret",
                            "configmap",
                            "ErrImageNeverPull",
                            "404",
                            "connection refused",
                        ]
                        if tag.lower() in event.get("message", "").lower()
                    }
                )
                if not tags:
                    continue
            else:
                tags = []
            print(
                "LEARN02LAB",
                json.dumps([int(time.time()), name, blocked, rows, tags]),
                flush=True,
            )
            del pending[name]
        if pending:
            time.sleep(3)
    if pending:
        print("LEARN02CENSORED", sorted(pending))
    return not pending


def main():
    if (
        os.getenv("GITHUB_ACTIONS") != "true"
        or os.getenv("RUN_LEARN02") != "1"
        or not re.fullmatch(r"kind-resurge-[a-f0-9]{12}", sys.argv[1])
    ):
        raise RuntimeError("CI only")
    for name, n, f in PLAN:
        deploy(name, n, None, f in ("path", "port"))
    if not collect(False):
        raise RuntimeError("missing baseline")
    for name, n, f in PLAN:
        if f:
            deploy(name, n, f, f in ("path", "port"))
    time.sleep(12)
    collect(True)


if __name__ == "__main__":
    main()
