import json
import time
from types import SimpleNamespace

import pytest

from resurge.bedi import (
    RELIABILITY,
    Action,
    Graph,
    calibrate,
    choose,
    fact,
    verify,
    verify_v1,
)
from resurge.bedi_live import investigate_alert
from resurge.bedi_replay import collect
from resurge.replay import Prediction, ReplayError


def test_reach_and_sensitivity():
    facts = tuple(fact(n, "status", "OOMKilled", n) for n in ("a", "b"))
    graph = Graph(("a", "b", "c"), (("a", "b"),), facts)
    assert graph.rank() == ["b", "a"]
    assert graph.reachable("c") == {"c"}
    cycle = Graph(graph.nodes, graph.edges + (("b", "a"),), facts)
    assert cycle.reachable("a") == {"a", "b"}
    a, b = Action("a", 1, 0.85), Action("b", 1, 0.85)
    assert choose(cycle, [b, a], set(), 1) == a
    assert choose(graph, [a, b], set(), 1) == b
    assert choose(graph, [a, Action("b", 2, 0.85)], set(), 2) == a
    assert choose(graph, [a, b], {"b"}, 1) == a
    assert choose(graph, [a, a], {"a"}, 2) is None
    assert choose(graph, [a], set(), 0.99) is None
    assert choose(graph, [Action("c", 1, 0.99)], set(), 2) is None
    assert choose(graph, [Action("b", 1, 0.5)], set(), 2) is None
    for cost in [0, -1, float("nan"), float("inf")]:
        with pytest.raises(ValueError):
            Action("a", cost, 0.9)
    with pytest.raises(ValueError):
        Graph(("a",), graph.edges, ())
    with pytest.raises(ValueError):
        Graph(graph.nodes, (), facts + facts)


def test_provenance_and_abstention():
    def check(signals, pred="Memory", refs=None, policy=verify):
        facts = tuple(
            fact("api", source, s, str(i)) for i, (source, s) in enumerate(signals)
        )
        graph = Graph(("api",), (), facts)
        return policy(
            graph,
            "api",
            refs if refs is not None else tuple(f.id for f in facts),
            Prediction(fault_object="api", root_cause=pred),
        )

    rows = [("status", "OOMKilled"), ("detail", "OOMKilled")]
    assert check(rows).prediction
    assert check(rows, refs=("fabricated",)).reason == "invalid_evidence"
    assert check(rows, pred="Configuration").reason == "unsupported_model"
    assert check(rows[:1]).reason == "missing_confirmation"
    for signal in ("Healthy", "ErrImagePull"):
        assert check([*rows, ("detail", signal)]).reason == "unknown_or_conflict"
    assert check([("status", "Unknown")]).prediction is None
    repeated = [("status", "CrashLoopBackOff"), ("detail", "CrashLoopBackOff")]
    assert check(repeated, "CrashLoop", policy=verify_v1).prediction
    assert check(repeated, "CrashLoop").reason == "missing_mechanism"
    assert RELIABILITY == calibrate()
    assert RELIABILITY[1] < 0.8 < RELIABILITY[2]


class Fake:
    namespace = "boutique"

    def __init__(self):
        self.steps = []
        self.detail = "Name: api-aa-bb\n  Reason: OOMKilled"

    def read(self, q):
        self.steps.append(q)
        return SimpleNamespace(content="NAME READY STATUS\napi-aa-bb 0/1 OOMKilled")

    def describe_prompt(self, pod, status):
        self.steps.append(SimpleNamespace(content=self.detail))
        return "safe"


def test_collect():
    end = time.monotonic() + 2
    graph, node, prompt = collect(Fake(), end)
    assert node == "api" and len(graph.facts) == 2 and prompt == "safe"
    for budget, deadline in [(2, end), (3, 0)]:
        with pytest.raises(ReplayError):
            collect(Fake(), deadline, budget)
    fake = Fake()
    fake.detail = "Name: other"
    with pytest.raises(ReplayError, match="target_mismatch"):
        collect(fake, end)


def test_live_boundary():
    class Reader:
        def read(self, namespace, service, limit):
            assert namespace == "resurge-lab" and service == "gateway"
            return b""

    trace = "f" * 32
    assert (
        json.loads(investigate_alert(Reader(), trace, time.monotonic() + 1))["abstain"]
        == "missing_confirmation"
    )
    with pytest.raises(TimeoutError):
        investigate_alert(Reader(), trace, 0)
    with pytest.raises(ValueError):
        investigate_alert(Reader(), "../x", time.monotonic() + 1)
