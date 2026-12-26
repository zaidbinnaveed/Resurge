"""Pure, bounded diagnosis policy. No evaluator, filesystem, or cluster access."""

import math
import random
import re
from dataclasses import dataclass
from hashlib import sha256
from typing import Literal

from resurge.replay import Prediction

UNKNOWN = "Unknown"
SIGNATURES = {
    "ImagePullBackOff": "ImagePull",
    "ErrImagePull": "ImagePull",
    "CreateContainerConfigError": "Configuration",
    "OOMKilled": "Memory",
    "CrashLoopBackOff": "CrashLoop",
    "BackOff": "CrashLoop",
    "Unavailable": "Unavailable",
}
CAUSES = tuple(sorted(set(SIGNATURES.values()))) + (UNKNOWN,)
Source = Literal["status", "detail", "probe", "span"]


@dataclass(frozen=True)
class Fact:
    node: str
    source: Source
    signal: str
    digest: str

    @property
    def id(self) -> str:
        return sha256(
            f"{self.node}:{self.source}:{self.signal}:{self.digest}".encode()
        ).hexdigest()


def fact(node: str, source: Source, signal: str, raw: str) -> Fact:
    return Fact(node, source, signal, sha256(raw.encode()).hexdigest())


@dataclass(frozen=True)
class Graph:
    nodes: tuple[str, ...]
    edges: tuple[tuple[str, str], ...]
    facts: tuple[Fact, ...]

    def __post_init__(self) -> None:
        nodes = set(self.nodes)
        if (
            len(nodes) != len(self.nodes)
            or len(nodes) > 128
            or len(self.edges) > 512
            or len(self.facts) > 512
            or any(not re.fullmatch("[a-z0-9-]{1,63}", n) for n in nodes)
        ):
            raise ValueError("nodes")
        if any(a not in nodes or b not in nodes for a, b in self.edges):
            raise ValueError("edge")
        if len({f.id for f in self.facts}) != len(self.facts) or any(
            f.node not in nodes
            or f.source not in ("status", "detail", "probe", "span")
            or not re.fullmatch("[0-9a-f]{64}", f.digest)
            or f.signal not in (*SIGNATURES, "Healthy", UNKNOWN)
            for f in self.facts
        ):
            raise ValueError("provenance")

    def reachable(self, start: str) -> set[str]:
        adjacency: dict[str, list[str]] = {n: [] for n in self.nodes}
        for a, b in self.edges:
            adjacency[a].append(b)
        seen = set[str]()
        stack = [start] if start in self.nodes else []
        while stack:
            node = stack.pop()
            if node not in seen:
                seen.add(node)
                stack.extend(adjacency[node])
        return seen

    def weights(self) -> dict[str, int]:
        abnormal = {f.node for f in self.facts if f.signal in SIGNATURES}
        reach = [self.reachable(n) for n in abnormal]
        return {n: sum(n in r for r in reach) for n in abnormal}

    def rank(self) -> list[str]:
        weights = self.weights()
        return sorted(weights, key=lambda n: (-weights[n], n))


@dataclass(frozen=True)
class Action:
    node: str
    cost: float
    reliability: float

    def __post_init__(self) -> None:
        if (
            not math.isfinite(self.cost)
            or self.cost <= 0
            or not 0.5 <= self.reliability <= 1
        ):
            raise ValueError("cost or reliability")


def entropy(p: float) -> float:
    return -sum(v * math.log2(v) for v in (p, 1 - p) if v > 0)


def choose(
    graph: Graph, actions: list[Action], spent: set[str], remaining: float
) -> Action | None:
    """Binary candidate confirmation channel with symmetric noise."""
    weights = graph.weights()
    total = 1 + sum(weights.values())  # reserve one unit of unknown mass
    options = []
    if not math.isfinite(remaining) or len(actions) > 128:
        return None
    for action in actions:
        if (
            action.node not in weights
            or action.node in spent
            or action.cost > remaining
        ):
            continue
        p = weights[action.node] / total
        r = action.reliability
        gain = entropy(p * r + (1 - p) * (1 - r)) - entropy(r)
        if gain > 0:
            options.append((-gain / action.cost, action.node, action.cost, action))
    return min(options, key=lambda x: x[:3])[3] if options else None


def signature(rows: list[Fact]) -> str:
    causes = {SIGNATURES[f.signal] for f in rows if f.signal in SIGNATURES}
    if len(causes) != 1 or any(f.signal == "Healthy" for f in rows):
        return UNKNOWN
    return next(iter(causes))


def simulate(seed: int, count: int) -> list[tuple[int, bool]]:
    """Independent noisy channels, including shared systematic errors."""
    rng = random.Random(seed)
    data = []
    for _ in range(count):
        truth = rng.choice(CAUSES)
        latent = rng.choice(CAUSES[:-1]) if rng.random() < 0.1 else truth
        votes = [latent if rng.random() < 0.8 else rng.choice(CAUSES) for _ in range(2)]
        known = set(votes) - {UNKNOWN}
        if len(known) == 1:
            guess = next(iter(known))
            data.append((votes.count(guess), guess == truth))
    return data


def calibrate() -> tuple[float, ...]:
    samples = simulate(501, 2000)
    return (
        0.0,
        *(
            (1 + sum(ok for k, ok in samples if k == i))
            / (2 + sum(k == i for k, _ in samples))
            for i in (1, 2)
        ),
    )


RELIABILITY = calibrate()


@dataclass(frozen=True)
class Diagnosis:
    prediction: Prediction | None
    confidence: float
    refs: tuple[str, ...]
    reason: str


def verify_v1(
    graph: Graph, node: str, refs: tuple[str, ...], proposal: Prediction | None
) -> Diagnosis:
    evidence = [f for f in graph.facts if f.node == node]
    ids = tuple(sorted(f.id for f in evidence))
    if sorted(refs) != list(ids) or not ids:
        return Diagnosis(None, 0.0, (), "invalid_evidence")
    cause = signature(evidence)
    if cause == UNKNOWN:
        return Diagnosis(None, 0.0, ids, "unknown_or_conflict")
    sources = {f.source for f in evidence if f.signal in SIGNATURES}
    confidence = RELIABILITY[min(len(sources), 2)]
    if not ({"status", "detail"} <= sources or {"probe", "span"} <= sources):
        return Diagnosis(None, confidence, ids, "missing_confirmation")
    if confidence < 0.8 or graph.rank() != [node]:
        return Diagnosis(None, confidence, ids, "uncertain")
    if (
        proposal is None
        or proposal.fault_object != node
        or SIGNATURES.get(proposal.root_cause, proposal.root_cause) != cause
    ):
        return Diagnosis(None, confidence, ids, "unsupported_model")
    return Diagnosis(proposal, confidence, ids, "supported")


def verify(
    graph: Graph, node: str, refs: tuple[str, ...], proposal: Prediction | None
) -> Diagnosis:
    """Exploratory v2. A repeated status is insufficient causal evidence."""
    result = verify_v1(graph, node, refs, proposal)
    if result.prediction is None and result.reason != "unsupported_model":
        return result
    evidence = [f for f in graph.facts if f.node == node]
    mechanisms = {"OOMKilled", "ErrImagePull"}
    if (
        len({f.digest for f in evidence}) < 2
        or not any(f.source == "detail" and f.signal in mechanisms for f in evidence)
        or any(f.signal == UNKNOWN for f in graph.facts)
    ):
        return Diagnosis(None, 0.0, result.refs, "missing_mechanism")
    return result
