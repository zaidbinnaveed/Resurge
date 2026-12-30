"""Read-only research policy. No live tools, labels or recovery interface."""

import hashlib
import json
import math
from dataclasses import asdict, dataclass
from enum import StrEnum
from itertools import islice


class State(StrEnum):
    HEALTHY = "HEALTHY"
    FAULTY = "FAULTY"
    UNKNOWN = "UNKNOWN"


# Source, method, unit, positive operational expectation, relevant hypotheses.
SCHEMA = {
    "baseline": ("load", "pre-window peer median", "ms", 40, ("delay",)),
    "client": ("load", "requests", "errors", 0, ("quota", "refused", "delay", "other")),
    "latency": ("load", "p95", "ms", 60, ("delay", "other")),
    "live": ("supervisor", "process", "bool", 1, ("exit",)),
    "ready": ("application", "ping", "bool", 1, ("exit", "other")),
    "correct": ("witness", "readback", "bool", 1, ("quota", "refused", "other")),
    "speed": ("witness", "transaction", "ms", 60, ("delay", "other")),
    "peer": ("inspector", "exchange", "bool", 1, ("refused", "other")),
    "wait": ("inspector", "exchange", "ms", 40, ("delay",)),
    "listen": ("kernel", "SO_ACCEPTCONN", "bool", 1, ("refused",)),
    "reject": ("journal", "rejection count", "errors", 0, ("quota",)),
    "wire": ("application", "ECONNREFUSED", "errors", 0, ("refused",)),
    "rtt": ("application", "exchange", "ms", 40, ("delay",)),
    "route": ("inspector", "endpoint match", "bool", 1, ("delay", "refused")),
    "cache": ("monitor", "status", "bool", 1, ("other",)),
    "repeat": ("verifier", "challenge", "bool", 1, ("other",)),
}
GROUPS = {
    "initial": ("client", "latency", "cache", "baseline"),
    "process": ("live", "ready"),
    "transaction": ("correct", "speed"),
    "dependency": ("peer", "wait", "route"),
    "mechanism": ("listen", "reject", "wire", "rtt"),
    "challenge": ("repeat",),
}
BUDGET = len(GROUPS)


@dataclass(frozen=True)
class Evidence:
    namespace: str
    entity: int
    kind: str
    at: int
    until: int
    value: float | None
    source: str
    method: str
    unit: str
    expected: int
    hypotheses: tuple[str, ...]
    dependencies: tuple[str, ...]
    available: bool
    provenance: str

    @property
    def identifier(self):
        return hashlib.sha256(
            json.dumps(asdict(self), sort_keys=True).encode()
        ).hexdigest()

    def valid(self, now, temporal=True):
        return (
            self.namespace == "lab"
            and type(self.entity) is int
            and self.entity in (0, 1)
            and self.kind in SCHEMA
            and (self.source, self.method, self.unit, self.expected, self.hypotheses)
            == SCHEMA[self.kind]
            and self.available is True
            and type(self.value) in (float, int)
            and math.isfinite(self.value)
            and 0 <= self.value <= 100000
            and (self.unit != "bool" or self.value in (0, 1))
            and (self.unit != "errors" or self.value in range(13))
            and type(self.at) is int
            and type(self.until) is int
            and 0 <= self.at <= now
            and self.at <= self.until <= self.at + 30000
            and (not temporal or now <= self.until)
            and isinstance(self.provenance, str)
            and all(c in "0123456789abcdef" for c in self.provenance)
            and len(self.provenance) == 64
            and self.dependencies == dependencies(self.kind)
        )

    @property
    def abnormal(self):
        return (
            self.value != self.expected
            if self.unit == "bool"
            else self.value > self.expected
        )


def dependencies(kind):
    return {
        "latency": ("client",),
        "speed": ("correct",),
        "wait": ("peer",),
        "rtt": ("client",),
        "wire": ("client",),
        "reject": ("client",),
        "repeat": ("route",),
    }.get(kind, ())


def record(entity, kind, value, at, ref):
    return Evidence(
        "lab",
        entity,
        kind,
        at,
        at + 30000,
        value,
        *SCHEMA[kind],
        dependencies(kind),
        value is not None,
        ref,
    )


def resolve(read, now, mode="bedi"):
    # Each fetch returns both replicas. Timing and byte accounting live outside the policy.
    seen = {}
    disputed = set()
    refs = {}
    events = []
    calls = []

    def fetch(group):
        if group not in GROUPS or group in calls or len(calls) >= BUDGET:
            raise ValueError("budget or tool")
        calls.append(group)
        try:
            items = list(islice(read(group), 33))
        except (OSError, TypeError, ValueError):
            return
        if len(items) > 32:
            return
        for e in items:
            if (
                not isinstance(e, Evidence)
                or not isinstance(e.kind, str)
                or e.kind not in GROUPS[group]
                or (mode == "no-live" and e.kind == "live")
                or not e.valid(now, mode != "no-time")
            ):
                continue
            key = e.entity, e.kind
            if key in seen and seen[key] != e.value:
                disputed.add(key)
            seen[key] = e.value
            refs[key] = e.identifier
            events.append((e.at, e.entity, e.kind, e.abnormal))

    def get(i, k):
        return None if (i, k) in disputed else seen.get((i, k))

    if mode == "functional":
        fetch("transaction")
    else:
        fetch("initial")
    if mode != "functional":
        fetch("process")
    if mode not in ("no-function", "functional"):
        fetch("transaction")
    if mode != "functional":
        fetch("dependency")

    def conflict(i):
        return any(j == i for j, _ in disputed) or any(
            get(i, k) != get(i, "correct")
            and None not in (get(i, k), get(i, "correct"))
            for k in ("cache", "ready", "live")
        )

    conflicts = [conflict(i) for i in range(2)]

    def suspect(i):
        return (
            conflicts[i]
            or any(get(i, k) != 1 for k in ("live", "ready", "correct", "peer"))
            or any(
                get(i, k) is None or get(i, k) > SCHEMA[k][3]
                for k in ("speed", "client", "latency", "wait")
            )
        )

    fixed = mode in ("enhanced", "graph", "fixed", "functional", "stat")
    if mode == "adaptive-direct":
        mode = "enhanced"
    if mode not in ("no-mechanism", "functional") and (
        fixed or any(map(suspect, range(2)))
    ):
        fetch("mechanism")
    if mode not in ("no-function", "functional") and (
        fixed or any(conflicts) or any(get(i, "correct") is None for i in range(2))
    ):
        fetch("challenge")
    states = []
    candidates = []
    reasons = []
    for i in range(2):
        v = {k: get(i, k) for k in SCHEMA}
        errors = (v["client"] or 0) > 0
        late = (v["latency"] or 0) > 60
        slow = (v["speed"] or 0) > 60
        failed = v["correct"] == 0
        verified = v["repeat"] == v["correct"] and v["repeat"] is not None
        normal = (
            v["ready"] == 1
            and v["peer"] == 1
            and v["wait"] is not None
            and v["wait"] <= 40
            and (mode == "no-live" or v["live"] == 1)
            and (
                (
                    mode == "no-function"
                    and v["client"] == 0
                    and v["latency"] is not None
                )
                or (v["correct"] == 1 and v["speed"] is not None)
            )
            and not (errors or late or slow)
        )
        abnormal = (
            failed and (errors or verified or v["live"] == 0 or v["peer"] == 0)
        ) or (late and slow)
        if mode == "no-function":
            abnormal = (errors and (v["peer"] == 0 or (v["reject"] or 0) > 0)) or (
                late and (v["wait"] or 0) > 40
            )
        if mode in ("functional", "enhanced", "stat", "graph"):
            abnormal = failed or slow or errors or late
        if mode == "functional":
            normal = v["correct"] == 1 and v["speed"] is not None and not slow
            abnormal = failed or slow
        blocked = (conflicts[i] and not verified) or any(j == i for j, _ in disputed)
        if mode in ("no-conflict", "enhanced", "functional", "stat", "graph"):
            blocked = False
        if mode == "no-conflict" and conflicts[i]:
            abnormal = True
        if (
            v["repeat"] is not None
            and v["correct"] is not None
            and not verified
            and mode != "no-conflict"
        ):
            blocked = True
        state = (
            State.UNKNOWN
            if blocked
            else State.FAULTY
            if abnormal
            else State.HEALTHY
            if normal
            else State.UNKNOWN
        )
        states.append(state)
        # Positive means mechanism evidence. Negative means a direct refutation.
        relations = {
            "quota": (
                ["reject"] if (v["reject"] or 0) > 0 else [],
                ["reject"] if v["reject"] == 0 else [],
            ),
            "refused": (
                [
                    k
                    for k in ("listen", "peer", "wire")
                    if (v[k] == 0 if k != "wire" else (v[k] or 0) > 0)
                ],
                [k for k in ("listen", "peer") if v[k] == 1],
            ),
            "delay": (
                [k for k in ("wait", "rtt") if (v[k] or 0) > 40],
                [k for k in ("wait", "rtt") if v[k] is not None and v[k] <= 40],
            ),
            "exit": (
                ["live"] if v["live"] == 0 else [],
                ["live"] if v["live"] == 1 else [],
            ),
        }
        reasons.append(relations)
        for cause, (pos, neg) in relations.items():
            if not pos or mode in ("functional", "no-mechanism"):
                continue
            dep = cause in ("delay", "refused")
            topology = v["route"] == 1 and mode != "no-graph"
            if mode == "no-graph" and dep:
                pos = [k for k in pos if k in ("wire", "rtt")]
                if not pos:
                    continue
            # Exclusive constraints on observed consequences and mechanism witnesses.
            accepted = {
                "quota": errors and failed,
                "refused": "listen" in pos and "peer" in pos and errors,
                "delay": late and slow and "wait" in pos and "rtt" in pos,
                "exit": v["ready"] == 0 and failed,
            }[cause]
            if mode == "no-function":
                accepted = errors or late
            if mode == "enhanced":
                accepted = cause != "refused" or "listen" in pos or "wire" in pos
            if mode == "graph":
                accepted = not dep or topology
            if mode == "stat":
                accepted = True
            if mode == "no-graph" and dep:
                accepted = (
                    errors and failed and "wire" in pos
                    if cause == "refused"
                    else late and slow and "rtt" in pos
                )
            if dep and mode not in ("enhanced", "stat", "no-graph") and not topology:
                accepted = False
            if mode != "no-conflict" and neg:
                accepted = False
            if (
                mode not in ("no-time", "enhanced", "stat", "graph")
                and dep
                and any(
                    t > u
                    for t, j, k, _ in events
                    if j == i and k == "listen"
                    for u, l, h, _ in events
                    if l == i and h == "client"
                )
            ):
                accepted = False
            strength = len(pos) + int(dep and topology and mode == "graph")
            if mode == "stat":
                strength = {
                    "quota": v["reject"] or 0,
                    "refused": v["wire"] or 0,
                    "delay": (v["rtt"] or 0) / max(1, v["baseline"] or 1),
                    "exit": int(v["live"] == 0),
                }[cause]
            candidates.append(
                (strength, i, cause, bool(accepted and state == State.FAULTY))
            )
    candidates.sort(reverse=True)
    state = (
        State.FAULTY
        if State.FAULTY in states
        else State.HEALTHY
        if all(s == State.HEALTHY for s in states)
        else State.UNKNOWN
    )
    eligible = [(i, k) for _, i, k, ok in candidates if ok]
    answer = (
        eligible[0]
        if len(eligible) == 1 or (eligible and mode in ("enhanced", "stat", "graph"))
        else None
    )
    if mode == "forced" and state == State.UNKNOWN:
        state = State.FAULTY
    if mode == "forced" and state == State.FAULTY and not answer:
        answer = candidates[0][1:3] if candidates else (0, "delay")
    return {
        "state": state,
        "answer": answer,
        "ranking": candidates,
        "conflicts": conflicts,
        "calls": calls,
        "relations": reasons,
        "refs": {f"{i}.{k}": v for (i, k), v in refs.items()},
        "timeline": sorted(set(events)),
    }
