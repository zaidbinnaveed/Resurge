"""Strict, bounded trace input used only by the observation worker."""

import json
import re
import time
from dataclasses import dataclass
from typing import Literal, Protocol
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, ValidationError
from sqlalchemy import Engine, text

from resurge.domain import State
from resurge.storage import Conflict, transition
from resurge.worker import claim, commit_lease

SERVICES = ("gateway", "checkout", "payment")
NAMESPACE = "resurge-lab"
MAX_BYTES = 32768
MODE = "observe-v1"


class Incomplete(Exception):
    """Evidence cannot support a finding."""


class Signal(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    version: Literal[1]
    kind: Literal["span", "log"]
    namespace: Literal["resurge-lab"]
    service: Literal["gateway", "checkout", "payment"]
    trace: str = Field(pattern="^[a-f0-9]{32}$")
    span: str = Field(pattern="^[a-f0-9]{16}$")
    parent: str = Field(pattern="^[a-f0-9]{16}$")
    status: Literal[200, 503]
    timestamp: float = Field(gt=0, allow_inf_nan=False)


class Logs(Protocol):
    def read(self, namespace: str, service: str, limit: int) -> bytes: ...


@dataclass(frozen=True)
class Finding:
    trace: str
    signals: tuple[Signal, ...]

    def summary(self) -> str:
        return json.dumps(
            {
                "contract": MODE,
                "trace": self.trace,
                "edges": [
                    [a.service, b.service]
                    for a, b in zip(self.signals, self.signals[1:], strict=False)
                ],
                "spans": [s.model_dump() for s in self.signals],
                "assessment": "healthy_transaction",
            },
            sort_keys=True,
        )


def investigate(
    reader: Logs, namespace: str, trace: str, *, now: float | None = None
) -> Finding:
    if (
        namespace != NAMESPACE
        or not re.fullmatch("[0-9a-f]{32}", trace)
        or not int(trace, 16)
    ):
        raise Incomplete("scope")
    when = time.time() if now is None else now
    parent = "0" * 16
    chain: list[Signal] = []
    for service in SERVICES:
        try:
            data = reader.read(namespace, service, MAX_BYTES)
        except (OSError, TimeoutError) as exc:
            raise Incomplete("unavailable") from exc
        if not data or len(data) > MAX_BYTES or len(data.splitlines()) > 64:
            raise Incomplete("size")
        try:
            records = [Signal.model_validate_json(line) for line in data.splitlines()]
        except ValidationError as exc:
            raise Incomplete("malformed") from exc
        matches = [r for r in records if r.trace == trace]
        if len(matches) != 2 or {r.kind for r in matches} != {"log", "span"}:
            raise Incomplete("incomplete")
        span = next(r for r in matches if r.kind == "span")
        if any(
            r.service != service
            or r.span != span.span
            or r.parent != parent
            or r.status != 200
            or not -2 <= when - r.timestamp <= 90
            for r in matches
        ):
            raise Incomplete("invalid_or_stale")
        if not int(span.span, 16) or any(other.span == span.span for other in chain):
            raise Incomplete("invalid_span")
        parent = span.span
        chain.append(span)
    return Finding(trace, tuple(chain))


def observe(engine: Engine, uid: UUID, scope: str, reader: Logs, trace: str) -> UUID:
    if scope != NAMESPACE:
        raise Conflict
    job = uuid4()
    with engine.begin() as db:
        if (
            db.execute(
                text("SELECT scope FROM incidents WHERE id=:id FOR UPDATE"), {"id": uid}
            ).scalar()
            != scope
        ):
            raise Conflict
        transition(db, uid, "observer", State.TRIAGED)
        db.execute(
            text("INSERT INTO jobs(id,incident,snapshot) VALUES (:id,:uid,:mode)"),
            {"id": job, "uid": uid, "mode": MODE},
        )
    lease = claim(engine, snapshot=MODE, job=job)
    if lease is None:
        raise Conflict
    try:
        finding = investigate(reader, scope, trace)
    except Incomplete:
        commit_lease(engine, lease, failed=True)
        raise
    commit_lease(engine, lease, evidence=finding.summary())
    return job
