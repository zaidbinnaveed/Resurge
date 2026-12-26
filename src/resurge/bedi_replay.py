"""Map pinned pod reads to canonical evidence without reading labels."""

import re
import time

from resurge.bedi import SIGNATURES, UNKNOWN, Action, Graph, choose, fact
from resurge.replay import Query, ReplayError, Snapshot


def collect(
    snapshot: Snapshot, deadline: float, budget: int = 3
) -> tuple[Graph, str, str]:
    if snapshot.steps or budget < 1 or not time.monotonic() < deadline:
        raise ReplayError("budget")
    listing = snapshot.read(Query(tool="GetResources", namespace=snapshot.namespace))
    pods = {}
    facts = []
    edges = []
    nodes = set[str]()
    for line in listing.content.splitlines()[1:]:
        row = line.split()
        if len(row) < 3 or not re.fullmatch("[a-z0-9-]{1,63}", row[0]):
            raise ReplayError("malformed_list")
        pod, status = row[0], row[2]
        component = pod.rsplit("-", 2)[0]
        if pod in nodes or not component:
            raise ReplayError("duplicate")
        nodes.update((pod, component))
        if component != pod:
            edges.append((component, pod))
        if status != "Running":
            pods[pod] = status
            facts.append(
                fact(
                    pod,
                    "status",
                    status if status in SIGNATURES else UNKNOWN,
                    listing.content,
                )
            )
    graph = Graph(tuple(sorted(nodes)), tuple(edges), tuple(facts))
    action = choose(graph, [Action(p, 2, 0.85) for p in pods], set(), budget - 1)
    if not action or not time.monotonic() < deadline:
        raise ReplayError("insufficient_evidence")
    pod = action.node
    prompt = snapshot.describe_prompt(pod, pods[pod])
    detail = snapshot.steps[-1].content
    if not time.monotonic() < deadline:
        raise ReplayError("timeout")
    if re.findall(r"^Name:[ \t]+(\S+)", detail, re.MULTILINE) != [pod]:
        raise ReplayError("target_mismatch")
    reasons = set(re.findall(r"^[ \t]*Reason:[ \t]+(\w+)", detail, re.MULTILINE))
    node = pod.rsplit("-", 2)[0]
    evidence = [fact(node, "status", pods[pod], listing.content)]
    for reason in sorted(reasons.intersection(SIGNATURES)):
        evidence.append(fact(node, "detail", reason, detail))
    others = [f for f in facts if f.node != pod]
    return Graph(graph.nodes, graph.edges, tuple(evidence + others)), node, prompt
