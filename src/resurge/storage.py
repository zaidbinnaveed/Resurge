"""PostgreSQL primitives. All methods take an explicit transaction."""

import os
from uuid import UUID

from sqlalchemy import Connection, Engine, create_engine, text

from resurge.domain import State, advance


class Conflict(Exception):
    pass


def database() -> Engine:
    return create_engine(
        os.environ["RESURGE_DB"],
        pool_size=3,
        max_overflow=1,
        hide_parameters=True,
        pool_pre_ping=True,
        connect_args={"connect_timeout": 4, "options": "-c statement_timeout=5000"},
    )


def record(db: Connection, incident: UUID, actor: str, event: str) -> None:
    db.execute(
        text("INSERT INTO audit(incident,actor,event) VALUES (:id,:actor,:event)"),
        {"id": incident, "actor": actor, "event": event},
    )


def transition(db: Connection, incident: UUID, actor: str, target: State) -> None:
    current = db.execute(
        text("SELECT state FROM incidents WHERE id=:id FOR UPDATE"), {"id": incident}
    ).scalar_one()
    try:
        advance(State(current), target)
    except ValueError as error:
        raise Conflict from error
    db.execute(
        text("UPDATE incidents SET state=:state,version=version+1 WHERE id=:id"),
        {"state": target.value, "id": incident},
    )
    record(db, incident, actor, target.value)
