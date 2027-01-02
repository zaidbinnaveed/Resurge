"""Offline development-policy contracts, no benchmark assets needed."""

import json
import subprocess
import sys

import pytest

from scripts.p07a import Reader, verify
from scripts.p07a_policy import (
    dependencies,
    discover,
    graph_rank,
    investigate,
    latency_ratios,
    mechanisms,
    route_mismatch,
)


class Fixture:
    def __init__(self, detail="", inventory="NAME TYPE\nother generic", config=""):
        self.steps = []
        self.data = {
            "pods": "NAME READY STATUS\nstore-123456789-x4xaa 0/1 CreateContainerConfigError",
            "nodes": "NAME STATUS\nworker Ready",
            "deployments": "NAME READY\nstore 0/1",
            "secrets": inventory,
            "DescribeResource": detail,
            "GetAppYAML": config,
        }

    def __call__(self, tool, **kwargs):
        value = self.data.get(
            kwargs.get("resource_type") if tool == "GetResources" else tool, ""
        )
        self.steps.append(
            {"action_input": kwargs, "observation": value, "action_name": tool}
        )
        return value


def test_complementary_evidence_and_duplication():
    warning = 'Warning Failed Error: secret "credentials" not found'
    for detail in [warning, warning + "\n" + warning]:
        candidates, supported = investigate(Fixture(detail), "demo", ["store"], "fixed")
        assert supported
        assert candidates[0] == {
            "fault_object": "app/store",
            "root_cause": "missing_secret_binding",
        }
        assert not investigate(Fixture(detail, ""), "demo", ["store"], "fixed")[1]
    assert not investigate(
        Fixture("Reason: Error\nReason: Error"), "demo", ["store"], "fixed"
    )[1]
    assert not investigate(
        Fixture(warning, "NAME TYPE\ncredentials opaque"), "demo", ["store"], "fixed"
    )[1]
    assert investigate(
        Fixture('configmap "settings" not found'), "demo", ["store"], "fixed"
    ) == ([], False)


def test_running_and_infrastructure():
    fixture = Fixture()
    fixture.data.update(
        pods="NAME READY STATUS\nstore-123456789-x4xaa 0/1 Running",
        nodes="NAME STATUS\nhost NotReady",
        resourcequota="requests.cpu: 5/4",
    )
    assert not discover(fixture, "demo", ["store"], "legacy")
    candidates = discover(fixture, "demo", ["store"], "typed")
    assert {item["fault_object"] for item in candidates} == {
        "node/host",
        "namespace/demo",
        "app/store",
    }


def test_budget_and_deduplication(tmp_path):
    class Executor:
        def execute(self, tool, kwargs):
            return {"observation": "record"}

    reader = Reader(Executor())
    reader("GetResources", namespace="sample", resource_type="pods")
    with pytest.raises(ValueError, match="duplicate"):
        reader("GetResources", resource_type="pods", namespace="sample")
    for i in range(18):
        reader("DescribeResource", name=str(i))
    with pytest.raises(ValueError, match="budget"):
        reader("GetAlerts")
    assert len(reader.steps) == 19
    path = tmp_path / "cache"
    path.write_bytes(b"changed")
    with pytest.raises(ValueError, match="integrity"):
        verify(path, "0" * 64)


def test_direction_and_missing_edges():
    names = ["a", "b", "c"]
    response = "[Service]: a (Entrypoint)\n[Upstream (Called By)]: c\n[Downstream (Calls)]:\na\n\u251c\u2500\u2500 b\n\u2502   \u2514\u2500\u2500 c"
    assert dependencies("a", response, names) == {("a", "b"), ("c", "a")}
    assert not dependencies("b", response, names)
    for mode in ("forward", "both", "weighted", "reverse", "fixed"):
        assert graph_rank(names, [], mode) == names
    assert graph_rank(names, [("a", "b")], "weighted")[0] == "b"
    assert graph_rank(names, [("a", "b")], "reverse")[0] == "a"
    assert graph_rank(names, [("a", "b"), ("b", "a")], "weighted") == names


def test_config_and_mechanisms():
    config = "- id: sample\n  uri: lb://${HOST:auth}\n  - Path=/orders/**"
    assert route_mismatch(config, "/orders/list", "orders")
    assert not route_mismatch(config, "/other", "orders")
    assert not route_mismatch(config, "/orders/list", "auth")
    assert mechanisms(
        "Readiness probe failed: dial tcp host:81: refused", "", "containerPort: 80"
    ) == [("readiness_probe_incorrect_port", "event")]
    assert mechanisms("Insufficient cpu", "", "") == [
        ("cpu_capacity_mismatch", "event")
    ]
    assert mechanisms("", "Access denied for user", "") == [
        ("mysql_invalid_credentials", "log")
    ]
    assert latency_ratios(
        [
            {
                "name": "a",
                "evidence": ["LATENCY_DEGRADATION Normal=0.00ms -> Current=8ms"],
            }
        ]
    ) == {"a": 8}


@pytest.mark.parametrize("case", ["../outside", "d24", "", "d00/../d01"])
def test_reject_unlisted_before_loading_assets(case):
    result = subprocess.run(
        [sys.executable, "-I", "scripts/score_replay.py", "--p07a"],
        input=json.dumps({"id": case}).encode(),
        capture_output=True,
        timeout=15,
        check=False,
    )
    assert (
        result.returncode and b"development only" in result.stderr and not result.stdout
    )
