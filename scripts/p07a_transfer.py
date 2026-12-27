"""Offline validation of a frozen fixture plan. Publish only sanitized counters."""

import hashlib
import json
import sys
import time
from collections import Counter
from pathlib import Path

from p07a import Reader
from p07a_policy import investigate
from p07a_replicas import ReplicaView

CAUSE = {
    "binding": "missing_secret_binding",
    "image": "incorrect_image_reference",
    "cpu": "cpu_capacity_mismatch",
    "memory": "memory_capacity_mismatch",
    "placement": "node_selector_mismatch",
    "config": None,
}


class SnapshotTools:
    def __init__(self, view):
        self.view = view

    def execute(self, tool, args):
        value = ""
        if tool == "GetResources":
            value = self.view.get(args["resource_type"], "")
        if tool == "DescribeResource":
            value = self.view["detail"].get(args["name"], "")
        if tool == "GetAppYAML":
            value = self.view["config"]
        return {"observation": value}


def variant(view, order):
    header, *rows = view["pods"].splitlines()
    if order in ("first", "last"):
        rows.sort(
            key=lambda line: line.split()[2] == "Running", reverse=order == "last"
        )
    return {
        **view,
        "pods": "\n".join([header, *rows]),
        "detail": {} if order == "masked" else view["detail"],
    }


def diagnose(view, name, arm):
    reader = Reader(SnapshotTools(view))
    start = time.perf_counter_ns()
    candidates, supported = investigate(
        ReplicaView(reader) if arm == "replica" else reader,
        "resurge-rollouts",
        [name],
        "hybrid" if arm == "replica" else arm,
    )
    elapsed = time.perf_counter_ns() - start
    top = candidates[0] if candidates else None
    return top, supported, len(reader.steps), elapsed


def score(data, plan):
    for arm in ("fixed", "weighted", "hybrid", "replica"):
        calibration = Counter()
        for name, _, fault in plan["calibration"]:
            answer, gate, _, _ = diagnose(data[name][1], name, arm)
            if answer:
                calibration[gate, "total"] += 1
                calibration[gate, "hits"] += int(
                    answer["root_cause"] == CAUSE[fault]
                    and answer["fault_object"] == "app/" + name
                )
        probs = {
            g: (1 + calibration[g, "hits"]) / (2 + calibration[g, "total"])
            for g in (False, True)
        }
        print("REP-01 calibration", arm, dict(calibration), probs)
        for order in ("healthy", "natural", "first", "last", "masked"):
            counts = Counter()
            for name, _, fault in plan["validation"]:
                view = data[name][int(order != "healthy")]
                answer, gate, steps, elapsed = diagnose(variant(view, order), name, arm)
                counts["n"] += 1
                counts["reads"] += steps
                counts["ns"] += elapsed
                if answer:
                    hit = int(
                        order != "healthy"
                        and answer["root_cause"] == CAUSE[fault]
                        and answer["fault_object"] == "app/" + name
                    )
                    counts["answers"] += 1
                    counts["joint"] += hit
                    counts["accepted"] += int(gate)
                    counts["accepted_hits"] += hit * int(gate)
                    counts["squared_error"] += (probs[gate] - hit) ** 2
            print("REP-01 result", arm, order, json.dumps(counts, sort_keys=True))


if __name__ == "__main__":
    payload = sys.stdin.buffer.read()
    path = Path("research/replica-01/plan.json")
    print(
        "REP-01 digests",
        hashlib.sha256(path.read_bytes()).hexdigest(),
        hashlib.sha256(payload).hexdigest(),
    )
    score(json.loads(payload), json.loads(path.read_bytes()))
