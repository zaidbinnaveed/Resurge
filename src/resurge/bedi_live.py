"""Bounded read-only investigation of P04 gateway failures."""

import itertools
import json
import re
import time
from uuid import UUID

from sqlalchemy import Engine, text

from resurge.bedi import Action, Graph, choose, fact, verify
from resurge.storage import Conflict, record
from resurge.telemetry import MAX_BYTES, NAMESPACE, SERVICES, Logs, Signal


def investigate_alert(reader: Logs, trace: str, deadline: float) -> str:
    if not re.fullmatch("[a-f0-9]{32}", trace) or not int(trace, 16):
        raise ValueError("trace")
    graph = Graph(
        SERVICES,
        tuple(itertools.pairwise(SERVICES)),
        (fact("gateway", "probe", "Unavailable", trace),),
    )
    action = choose(graph, [Action(n, 1, 0.85) for n in SERVICES], set(), 1)
    if action is None or not time.monotonic() < deadline:
        raise TimeoutError
    raw = reader.read(NAMESPACE, action.node, MAX_BYTES)
    if len(raw) > MAX_BYTES or len(raw.splitlines()) > 64:
        raise ValueError("size")
    signals = [Signal.model_validate_json(line) for line in raw.splitlines()]
    matches = [s for s in signals if s.trace == trace and s.kind == "span"]
    if not time.monotonic() < deadline:
        raise TimeoutError
    if len(matches) == 1:
        span = matches[0]
        if (
            span.service != action.node
            or not -2 <= time.time() - span.timestamp <= 90
            or not int(span.trace, 16)
            or not int(span.span, 16)
            or span.parent != "0" * 16
        ):
            raise ValueError("invalid span")
        graph = Graph(
            graph.nodes,
            graph.edges,
            graph.facts
            + (
                fact(
                    action.node,
                    "span",
                    "Unavailable" if span.status == 503 else "Healthy",
                    span.model_dump_json(),
                ),
            ),
        )
    result = verify(graph, action.node, tuple(f.id for f in graph.facts), None)
    return json.dumps(
        {
            "policy": "bedi-v2",
            "read": action.node,
            "cost": action.cost,
            "refs": result.refs,
            "abstain": result.reason,
        },
        sort_keys=True,
    )


def persist(engine: Engine, uid: UUID, event: str) -> None:
    with engine.begin() as db:
        scope = db.execute(
            text(
                "SELECT scope FROM incidents WHERE id=:uid AND state='detected' FOR UPDATE"
            ),
            {"uid": uid},
        ).scalar_one_or_none()
        if scope != NAMESPACE:
            raise Conflict
        record(db, uid, "bedi-v2", event)
