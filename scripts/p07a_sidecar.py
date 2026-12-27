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


def warning_cause(warning, *, scoped, tls):
    records = [
        line
        for line in warning.lower().splitlines()
        if "readiness probe failed" in line
    ]
    if not records:
        return None
    if not scoped:
        records = [warning.lower()]
    causes = set()
    for record in records:
        if "connection refused" in record:
            causes.add("port")
        elif "server gave http" in record or (
            tls
            and "https://" in record
            and (
                "first record does not look like a tls handshake" in record
                or "wrong version number" in record
            )
        ):
            causes.add("protocol")
    if len(causes) == 1:
        return "readiness_probe_incorrect_" + causes.pop()
    return None


def rule(reader, arm):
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
        cause = warning_cause(
            warning,
            scoped=arm in ("scoped", "combined", "gated"),
            tls=arm in ("tls", "combined", "gated"),
        )
        if cause:
            return prediction("app/" + app(pod[0]), cause)
    return None


class PairTools(SnapshotTools):
    def execute(self, tool, args):
        if tool == "GetAppYAML":
            return {"observation": self.view["configs"].get(args["app_name"], "")}
        return super().execute(tool, args)


def corroborate(config, cause):
    import yaml

    containers = yaml.safe_load(config)["spec"]["template"]["spec"]["containers"]
    checks = []
    for container in containers:
        probe = container.get("readinessProbe", {}).get("httpGet")
        if not probe:
            continue
        ports = {p["containerPort"] for p in container.get("ports", [])}
        if cause == "readiness_probe_incorrect_port":
            checks.append(bool(ports) and probe["port"] not in ports)
        else:
            checks.append(
                cause == "readiness_probe_incorrect_protocol"
                and probe.get("scheme") == "HTTPS"
                and probe["port"] in ports
            )
    return checks == [True]


def evaluate(data, plan):
    for arm in ("both", "rule", "bounded", "scoped", "tls", "combined", "gated"):
        for order in ("healthy", "early", "late", "masked"):
            counts = Counter()
            for i, (name, _, fault) in enumerate(plan["validation"]):
                other = plan["validation"][i - 1][0]
                case = data[name][
                    {"healthy": 0, "early": 1, "late": 2, "masked": 2}[order]
                ]
                control = data[other][0]
                view = combine(case, control, order)
                view["configs"] = {name: case["config"], other: control["config"]}
                reader = Reader(PairTools(view))
                start = time.perf_counter_ns()
                if arm != "both":
                    answer = rule(reader, arm)
                    gate = False
                    if answer and arm in ("bounded", "gated"):
                        config = reader(
                            "GetAppYAML", app_name=answer["fault_object"][4:]
                        )
                        gate = corroborate(config, answer["root_cause"])
                else:
                    proposals, gate = investigate(
                        ReplicaView(reader),
                        "resurge-rollouts",
                        sorted(view["configs"]),
                        "containers",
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
                    if arm in ("both", "bounded", "gated"):
                        counts["squared_error"] += (
                            (2 / 3 if gate else 1 / 3) - int(correct)
                        ) ** 2
            print("REP-04 result", arm, order, json.dumps(counts, sort_keys=True))


if __name__ == "__main__":
    payload = sys.stdin.buffer.read()
    plan = Path("research/replica-04/plan.json").read_bytes()
    print(
        "REP-04 digests",
        hashlib.sha256(plan).hexdigest(),
        hashlib.sha256(payload).hexdigest(),
    )
    data = json.loads(payload)
    for i in (1, 2):
        warnings = [
            " ".join(pair[i]["detail"].values()).lower() for pair in data.values()
        ]
        print(
            "REP-04 warning counts",
            i,
            {
                k: sum(k in w for w in warnings)
                for k in (
                    "connection refused",
                    "server gave http",
                    "404",
                    "tls handshake",
                    "https://",
                    "eof",
                    "reset by peer",
                )
            },
        )
    evaluate(data, json.loads(plan))
