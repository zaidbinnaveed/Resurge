"""Exploratory synthetic development only. No archive, cluster or broker imports."""

import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from random import Random
from statistics import mean

from resurge.bedi import Action, Graph, choose, fact

NODES = ("a", "b", "c", "d")
FAMILIES = ("memory", "image", "config", "dependency")
TOPOLOGIES = (
    (("a", "b"), ("b", "c"), ("c", "d")),
    (("a", "b"), ("a", "c"), ("b", "d"), ("c", "d")),
    (("a", "b"), ("b", "a"), ("b", "c")),
    (("a", "b"), ("c", "d")),
)


@dataclass(frozen=True)
class View:
    graph: Graph
    candidates: tuple[str, ...]
    channels: dict[str, tuple[str | None, str | None]]


def generate(seed, count, reverse=False):
    rng = Random(seed)
    for i in range(count):
        edges = TOPOLOGIES[i % 4]
        truth = rng.choice((*NODES, None))
        cause = rng.choice(FAMILIES)
        propagation = tuple((b, a) for a, b in edges) if reverse else edges
        potential = Graph(NODES, propagation, ())
        active = {
            n for n in NODES if truth in potential.reachable(n) and rng.random() < 0.9
        }
        if truth:
            active.add(truth)
        active.update(rng.sample(NODES, 2))
        candidates = tuple(sorted(active))
        facts = tuple(
            fact(n, "status", "Unavailable", f"{n}:unavailable") for n in candidates
        )
        channels = {}
        for n in candidates:

            def observe(sensitivity, false_positive, node=n, truth=truth, cause=cause):
                if rng.random() < 0.08:
                    return None
                if node == truth and rng.random() < sensitivity:
                    return cause
                if rng.random() < false_positive:
                    return rng.choice(FAMILIES)
                return "clear"

            channels[n] = (observe(0.88, 0.25), observe(0.8, 0.2))
        yield View(Graph(NODES, edges, facts), candidates, channels), (truth, cause)


def decide(view, policy):
    # Both read-only channels cost one each. Select before exposing any response.
    nodes = view.candidates
    if policy == "fixed":
        node = nodes[0]
    else:
        action = choose(view.graph, [Action(n, 2, 0.85) for n in nodes], set(), 2)
        if action is None:
            raise ValueError("empty action set")
        node = action.node
    event, metric = view.channels[node]
    if event != metric or event not in FAMILIES:
        return None
    return node, event


def evaluate(policy, reverse=False):
    table = defaultdict(Counter)
    for view, label in generate(601, 4000):
        pred = decide(view, policy)
        if pred:
            table[pred[1]][pred == label] += 1

    def confidence(family):
        bucket = table[family]
        return (1 + bucket[True]) / (2 + sum(bucket.values()))

    out = Counter()
    scores = []
    families = defaultdict(Counter)
    for view, label in generate(603 if reverse else 602, 1600, reverse):
        pred = decide(view, policy)
        group = label[1] if label[0] else "unknown"
        families[group]["cases"] += 1
        out["reads"] += 2
        if pred:
            probability = confidence(pred[1])
            scores.append((probability - int(pred == label)) ** 2)
            if probability >= 0.9:
                out["answers"] += 1
                out["correct"] += int(pred == label)
                families[group]["correct"] += int(pred == label)
                families[group]["wrong"] += int(pred != label)
    return {
        "policy": policy,
        "reversed": reverse,
        "counts": dict(out),
        "conditional_brier": mean(scores) if scores else None,
        "agreements": len(scores),
        "confidence": {k: confidence(k) for k in FAMILIES},
        "families": {k: dict(v) for k, v in families.items()},
    }


if __name__ == "__main__":
    for policy in ("fixed", "graph"):
        for reverse in (False, True):
            print(json.dumps(evaluate(policy, reverse), sort_keys=True))
