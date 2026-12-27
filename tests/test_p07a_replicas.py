"""Test the transformation and scope before collecting new lab evidence."""

import json
from itertools import permutations
from pathlib import Path

from scripts.p07a import Reader
from scripts.p07a_policy import investigate
from scripts.p07a_replicas import ReplicaView, prioritize


def test_prioritize():
    healthy = "cart-abcde1234-abcde 1/1 Running"
    unready = "cart-abcde1234-abcdf 0/1 Running"
    broken = "cart-1234abcde-12345 0/1 Failed"
    other = "auth-1234abcde-abcde 1/1 Running"
    for a, b, c in permutations([healthy, unready, broken]):
        original = f"HEADER\n{a}\n{other}\n{b}\n{c}"
        table = prioritize(original)
        assert table.splitlines() == ["HEADER", healthy, other, unready, broken]
        assert prioritize(table) == table


def test_audit_is_unchanged():
    table = "HEADER\ncart-abcde1234-abcde 0/1 Pending\ncart-1234abcde-abcde 1/1 Running"

    class Tools:
        def execute(self, *args):
            return {"observation": table}

    reader = Reader(Tools())
    view = ReplicaView(reader)
    assert view("GetResources", resource_type="pods").endswith("Pending")
    assert reader.steps[0]["observation"] == table
    assert view("DescribeResource", resource_type="pods") == table
    assert len(reader.steps) == len(view.steps) == 2


def test_plan():
    plan = json.loads(Path("research/replica-01/plan.json").read_bytes())
    for field in range(3):
        assert {r[field] for r in plan["calibration"]}.isdisjoint(
            r[field] for r in plan["validation"]
        )
    assert len({r[0] for r in plan["validation"] + plan["calibration"]}) == 6


def test_partial_readiness_requires_detail():
    class Tools:
        def execute(self, tool, args):
            if tool == "GetResources" and args["resource_type"] == "pods":
                return {
                    "observation": "NAME READY STATUS\nstore-123456789-abcde 1/3 Running"
                }
            return {"observation": ""}

    for mode, expected in (("hybrid", False), ("containers", True)):
        reader = Reader(Tools())
        _, supported = investigate(reader, "demo", ["store"], mode)
        assert (
            any(step["action_name"] == "DescribeResource" for step in reader.steps)
            == expected
        )
        assert not supported


def test_scoped_probe_evidence(monkeypatch):
    monkeypatch.syspath_prepend("scripts")
    from p07a_sidecar import warning_cause

    start = "Startup probe failed: connection refused\n"
    tls = "Readiness probe failed: Get https://demo:8080 tls: first record does not look like a TLS handshake"
    assert (
        warning_cause(start + tls, scoped=False, tls=False)
        == "readiness_probe_incorrect_port"
    )
    assert (
        warning_cause(start + tls, scoped=True, tls=True)
        == "readiness_probe_incorrect_protocol"
    )
    assert (
        warning_cause(
            start + "Readiness probe failed: status 404", scoped=True, tls=True
        )
        is None
    )
    assert (
        warning_cause(
            tls + "\nReadiness probe failed: connection refused", scoped=True, tls=True
        )
        is None
    )


def test_bound_warning(monkeypatch):
    monkeypatch.syspath_prepend("scripts")
    from p07a_sidecar import corroborate

    def config(port):
        return json.dumps(
            {
                "spec": {
                    "template": {
                        "spec": {
                            "containers": [
                                {
                                    "ports": [{"containerPort": 8000}],
                                    "readinessProbe": {
                                        "httpGet": {"port": port, "scheme": "HTTPS"}
                                    },
                                },
                                {"name": "helper"},
                            ]
                        }
                    }
                }
            }
        )

    assert corroborate(config(8000), "readiness_probe_incorrect_protocol")
    assert not corroborate(config(8000), "readiness_probe_incorrect_port")
    assert corroborate(config(8001), "readiness_probe_incorrect_port")
    assert not corroborate(config(8001), "readiness_probe_incorrect_protocol")
