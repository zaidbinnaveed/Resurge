"""One-shot deterministic replay worker. Jobs are always locked before incidents."""

from dataclasses import dataclass
from uuid import UUID, uuid4

from sqlalchemy import Engine, text

from resurge.domain import State
from resurge.storage import Conflict, database, transition


@dataclass(frozen=True)
class Lease:
    job: UUID
    owner: UUID
    generation: int


def claim(engine: Engine) -> Lease | None:
    with engine.begin() as db:
        row = db.execute(
            text("""
            SELECT id,incident,generation FROM jobs
            WHERE status='queued' OR (status='running' AND lease_until<=clock_timestamp())
            ORDER BY created_at,id LIMIT 1 FOR UPDATE SKIP LOCKED
        """)
        ).one_or_none()
        if row is None:
            return None
        if row.generation >= 3:
            db.execute(
                text("UPDATE jobs SET status='failed' WHERE id=:id"), {"id": row.id}
            )
            transition(db, row.incident, "worker", State.INSUFFICIENT_EVIDENCE)
            transition(db, row.incident, "worker", State.ESCALATED)
            return None
        if not row.generation:
            transition(db, row.incident, "worker", State.INVESTIGATING)
        owner = uuid4()
        db.execute(
            text("""
            UPDATE jobs SET status='running',owner=:owner,generation=generation+1,
            lease_until=clock_timestamp()+interval '30 seconds' WHERE id=:id
        """),
            {"id": row.id, "owner": owner},
        )
        return Lease(row.id, owner, row.generation + 1)


def commit_lease(engine: Engine, lease: Lease, *, heartbeat: bool = False) -> None:
    with engine.begin() as db:
        incident = db.execute(
            text("""
            UPDATE jobs SET status=:status, lease_until=clock_timestamp()+interval '30 seconds'
            WHERE id=:id AND owner=:owner AND generation=:generation
            AND status='running' AND lease_until>clock_timestamp()
            RETURNING incident
        """),
            {
                "id": lease.job,
                "owner": lease.owner,
                "generation": lease.generation,
                "status": "running" if heartbeat else "completed",
            },
        ).scalar_one_or_none()
        if incident is None:
            raise Conflict
        if heartbeat:
            return
        db.execute(
            text("""
            INSERT INTO evidence(id,incident,run,source,summary)
            VALUES (:id,:incident,:run,'fake-v1','Synthetic checkout fixture reports a timeout')
        """),
            {"id": uuid4(), "incident": incident, "run": lease.job},
        )
        transition(db, incident, "worker", State.DIAGNOSED)


def main() -> None:
    engine = database()
    if lease := claim(engine):
        commit_lease(engine, lease)


if __name__ == "__main__":
    main()
