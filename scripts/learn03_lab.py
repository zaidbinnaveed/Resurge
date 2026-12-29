"""Disposable kind fixtures. Keep injection plans separate from numeric observations."""

import json
import math
import os
import random
import re
import sys
import time
from pathlib import Path

from p07a_capture import k

FAULTS = ["cpu", "disk", "delay", "loss"]


def plan():
    rng = random.Random(703)
    for batch in range(24):
        split = (
            "train"
            if batch < 10
            else "dev"
            if batch < 14
            else "cal"
            if batch < 18
            else "validation"
        )
        limit = rng.choice([200, 300, 400] if batch < 18 else [150, 350])
        load = rng.choice([1, 2, 3] if batch < 18 else [2, 4]) + batch / 100
        for slot, fault in enumerate(rng.sample(FAULTS, 4)):
            yield {
                "batch": batch,
                "slot": slot,
                "split": split,
                "limit": limit,
                "load": load,
                "fault": fault,
                "target": rng.randrange(2),
                "strength": rng.randint(8, 14) if batch < 18 else rng.randint(5, 10),
                "seed": rng.randrange(10**7),
            }


def deploy(row):
    name = "probe-" + str(row["slot"])
    containers = []
    volumes = []
    for i in range(2):
        ident = f"svc-{i}"
        args = [
            row["seed"] + i,
            row["fault"] if row["target"] == i else "",
            row["load"],
            row["strength"],
        ]
        volumes.append({"name": ident, "emptyDir": {"sizeLimit": "4Mi"}})
        containers.append(
            {
                "name": ident,
                "image": "resurge-lab:local",
                "imagePullPolicy": "Never",
                "command": [
                    "/opt/app/.venv/bin/python",
                    "-I",
                    "-c",
                    Path("scripts/learn03_probe.py").read_text(),
                    json.dumps(args),
                ],
                "volumeMounts": [{"name": ident, "mountPath": "/scratch"}],
                "resources": {
                    "requests": {"cpu": "10m", "memory": "16Mi"},
                    "limits": {
                        "cpu": f"{row['limit']}m",
                        "memory": "48Mi",
                        "ephemeral-storage": "12Mi",
                    },
                },
                "securityContext": {
                    "allowPrivilegeEscalation": False,
                    "readOnlyRootFilesystem": True,
                    "capabilities": {"drop": ["ALL"]},
                },
            }
        )
    labels = {"app": name}
    pod = {
        "automountServiceAccountToken": False,
        "terminationGracePeriodSeconds": 1,
        "containers": containers,
        "volumes": volumes,
        "securityContext": {
            "runAsNonRoot": True,
            "runAsUser": 65532,
            "fsGroup": 65532,
            "seccompProfile": {"type": "RuntimeDefault"},
        },
    }
    obj = {
        "apiVersion": "apps/v1",
        "kind": "Deployment",
        "metadata": {"name": name},
        "spec": {
            "replicas": 1,
            "revisionHistoryLimit": 0,
            "strategy": {"type": "Recreate"},
            "selector": {"matchLabels": labels},
            "template": {
                "metadata": {"labels": {**labels, "batch": str(row["batch"])}},
                "spec": pod,
            },
        },
    }
    k("apply", "-f", "-", payload=obj)


def parse(message):
    data = json.loads(message)
    if (
        len(data) != 3
        or type(data[0]) is not int
        or any(
            len(v) != 14
            or not all(type(x) in (int, float) and math.isfinite(x) for x in v)
            for v in data[1:]
        )
    ):
        raise ValueError("invalid observation")
    return data


def main():
    if (
        os.getenv("GITHUB_ACTIONS") != "true"
        or os.getenv("RUN_LEARN03") != "1"
        or not re.fullmatch(r"kind-resurge-[a-f0-9]{12}", sys.argv[1])
    ):
        raise RuntimeError("CI only")
    deadline = time.monotonic() + 720
    rows = list(plan())
    for batch in range(24):
        for row in rows[batch * 4 : batch * 4 + 4]:
            deploy(row)
        end = min(deadline, time.monotonic() + 55)
        found = {}
        while len(found) < 4 and time.monotonic() < end:
            time.sleep(2)
            for pod in json.loads(
                k("get", "pods", "-l", f"batch={batch}", "-o", "json")
            )["items"]:
                slot = int(pod["metadata"]["labels"]["app"][-1])
                for c in pod.get("status", {}).get("containerStatuses", []):
                    term = c["state"].get("terminated") or c.get("lastState", {}).get(
                        "terminated"
                    )
                    if term and term["exitCode"] == 0 and term.get("message"):
                        found.setdefault(slot, {})[c["name"]] = parse(term["message"])
            if len(found) == 4 and any(len(v) != 2 for v in found.values()):
                found = {i: v for i, v in found.items() if len(v) == 2}
        if len(found) != 4:
            raise TimeoutError(f"incomplete batch {batch}")
        for slot in range(4):
            print(
                "LEARN03DATA",
                json.dumps(
                    [batch, slot, found[slot]["svc-0"], found[slot]["svc-1"]],
                    separators=(",", ":"),
                ),
                flush=True,
            )


if __name__ == "__main__":
    main()
