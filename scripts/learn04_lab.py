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

FAULTS = ["sync", "quota", "delay", "reset", "healthy", "refused"]


def plan():
    rng = random.Random(704)
    batch = 0
    for split, count in (("train", 15), ("dev", 5), ("cal", 10), ("validation", 10)):
        classes = FAULTS if count == 10 else FAULTS[:5]
        labels = classes * (count * 3 // len(classes))
        rng.shuffle(labels)
        for _ in range(count):
            style = (
                "fanout" if split == "validation" else rng.choice(["serial", "overlap"])
            )
            limit = rng.choice(
                [180, 270, 360] if split != "validation" else [160, 240, 320]
            )
            load = rng.choice([1, 2, 3]) + batch / 100
            for slot in range(3):
                yield {
                    "batch": batch,
                    "slot": slot,
                    "split": split,
                    "limit": limit,
                    "load": load,
                    "style": style,
                    "fault": labels.pop(),
                    "target": rng.randrange(2),
                    "strength": rng.randint(6, 12)
                    if split in ("train", "dev")
                    else rng.randint(4, 10),
                    "seed": rng.randrange(10**7),
                    "decoy": rng.randrange(2),
                }
            batch += 1


def deploy(row):
    name = "probe-" + str(row["slot"])
    containers = []
    volumes = []
    for i in range(2):
        ident = f"svc-{i}"
        args = [
            row["seed"] + i * 100,
            row["fault"] if row["target"] == i else "",
            row["strength"],
            row["load"],
            row["style"],
            i == row["decoy"],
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
                    Path("scripts/learn04_probe.py").read_text(),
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
            len(v) != 15
            or not all(type(x) in (int, float) and math.isfinite(x) for x in v)
            for v in data[1:]
        )
    ):
        raise ValueError("invalid observation")
    return data


def main():
    if (
        os.getenv("GITHUB_ACTIONS") != "true"
        or os.getenv("RUN_LEARN04") != "1"
        or not re.fullmatch(r"kind-resurge-[a-f0-9]{12}", sys.argv[1])
    ):
        raise RuntimeError("CI only")
    deadline = time.monotonic() + 720
    rows = list(plan())
    for batch in range(40):
        for row in rows[batch * 3 : batch * 3 + 3]:
            deploy(row)
        end = min(deadline, time.monotonic() + 55)
        found = {}
        reads = []
        while len(found) < 3 and time.monotonic() < end:
            time.sleep(2)
            mark = time.perf_counter()
            payload = k("get", "pods", "-l", f"batch={batch}", "-o", "json")
            reads.append([round(1000 * (time.perf_counter() - mark), 2), len(payload)])
            for pod in json.loads(payload)["items"]:
                slot = int(pod["metadata"]["labels"]["app"][-1])
                for c in pod.get("status", {}).get("containerStatuses", []):
                    term = c["state"].get("terminated") or c.get("lastState", {}).get(
                        "terminated"
                    )
                    if term and term["exitCode"] == 0 and term.get("message"):
                        found.setdefault(slot, {})[c["name"]] = parse(term["message"])
            if len(found) == 3 and any(len(v) != 2 for v in found.values()):
                found = {i: v for i, v in found.items() if len(v) == 2}
        if len(found) != 3:
            raise TimeoutError(f"incomplete batch {batch}")
        print("LEARN04COST", json.dumps([batch, reads]), flush=True)
        for slot in range(3):
            print(
                "LEARN04DATA",
                json.dumps(
                    [batch, slot, found[slot]["svc-0"], found[slot]["svc-1"]],
                    separators=(",", ":"),
                ),
                flush=True,
            )


if __name__ == "__main__":
    main()
