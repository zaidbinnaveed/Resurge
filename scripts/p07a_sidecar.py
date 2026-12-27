"""Offline REP-02 paired comparisons. No cluster credentials or action path."""

import hashlib
import json
import sys
import time
from collections import Counter
from pathlib import Path

from p07a import Reader
from p07a_policy import app, investigate, prediction, rows
from p07a_replicas import ReplicaView
from p07a_transfer import SnapshotTools


def combine(case, control, order):
    merged = {**case}
    for table in ("pods", "deployments"):
        header, *body = case[table].splitlines()
        body.extend(control[table].splitlines()[1:])
        if table == "pods" and order in ("first", "last"):
            body.sort(
                key=lambda line: line.split()[1] == "1/2", reverse=order == "first"
            )
        merged[table] = "\n".join([header, *body])
    if order == "masked":
        merged["detail"] = {}
    return merged


def rule(reader):
    for pod in rows(
        reader("GetResources", resource_type="pods", namespace="resurge-rollouts")
    ):
        if len(set(pod[1].split("/"))) == 1:
            continue
        warning = reader(
            "DescribeResource",
            resource_type="pods",
            name=pod[0],
            namespace="resurge-rollouts",
        ).lower()
        if "readiness probe failed" in warning:
            if "connection refused" in warning:
                return prediction(
                    "app/" + app(pod[0]), "readiness_probe_incorrect_port"
                )
            if "server gave http" in warning:
                return prediction(
                    "app/" + app(pod[0]), "readiness_probe_incorrect_protocol"
                )
    return None


class PairTools(SnapshotTools):
    def execute(self, tool, args):
        if tool == "GetAppYAML":
            return {"observation": self.view["configs"].get(args["app_name"], "")}
        return super().execute(tool, args)


def evaluate(data, plan):
    for arm in ("hybrid", "ordering", "partial", "both", "rule"):
        for order in ("healthy", "natural", "first", "last", "masked"):
            counts = Counter()
            for i, (name, _, fault) in enumerate(plan["validation"]):
                other = plan["validation"][i - 1][0]
                case = data[name][int(order != "healthy")]
                control = data[other][0]
                view = combine(case, control, order)
                view["configs"] = {name: case["config"], other: control["config"]}
                reader = Reader(PairTools(view))
                start = time.perf_counter_ns()
                if arm == "rule":
                    answer = rule(reader)
                    gate = False
                else:
                    proposals, gate = investigate(
                        ReplicaView(reader) if arm in ("ordering", "both") else reader,
                        "resurge-rollouts",
                        sorted(view["configs"]),
                        "containers" if arm in ("partial", "both") else "hybrid",
                    )
                    answer = proposals[0] if proposals else None
                counts["ns"] += time.perf_counter_ns() - start
                counts["n"] += 1
                counts["reads"] += len(reader.steps)
                if answer:
                    correct = (
                        order != "healthy"
                        and fault != "path"
                        and answer
                        == prediction(
                            "app/" + name, "readiness_probe_incorrect_" + fault
                        )
                    )
                    counts["answers"] += 1
                    counts["joint"] += int(correct)
                    counts["accepted"] += int(gate)
                    counts["accepted_hits"] += int(correct and gate)
                    if arm != "rule":
                        counts["squared_error"] += (
                            (2 / 3 if gate else 1 / 3) - int(correct)
                        ) ** 2
            print("REP-02 result", arm, order, json.dumps(counts, sort_keys=True))


if __name__ == "__main__":
    payload = sys.stdin.buffer.read()
    plan = Path("research/replica-02/plan.json").read_bytes()
    print(
        "REP-02 digests",
        hashlib.sha256(plan).hexdigest(),
        hashlib.sha256(payload).hexdigest(),
    )
    evaluate(json.loads(payload), json.loads(plan))
