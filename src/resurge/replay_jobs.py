"""Operator-only development runner. Never set a case from model output."""

import json
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from uuid import UUID, uuid4

from sqlalchemy import Engine, text

from resurge.domain import State
from resurge.replay import MODEL, NS, Inference, ReplayError, Snapshot, infer
from resurge.storage import Conflict, transition
from resurge.worker import Lease, commit_lease


def enqueue(engine: Engine, incident: UUID, scope: str, case: str) -> UUID:
    if case not in NS:
        raise ReplayError("case_denied")
    job = uuid4()
    with engine.begin() as db:
        if (
            db.execute(
                text("SELECT scope FROM incidents WHERE id=:id FOR UPDATE"),
                {"id": incident},
            ).scalar()
            != scope
        ):
            raise Conflict
        transition(db, incident, "development-operator", State.TRIAGED)
        db.execute(
            text("INSERT INTO jobs(id,incident,snapshot) VALUES (:id,:incident,:case)"),
            {"id": job, "incident": incident, "case": case},
        )
    return job


def execute(
    engine: Engine, lease: Lease, root: Path, binary: Path, model: Path
) -> tuple[Inference, dict[str, object]]:
    if not lease.snapshot or lease.snapshot not in NS:
        raise Conflict
    try:
        snapshot = Snapshot(lease.snapshot, root)
        prompt = snapshot.prompt()
        with ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(infer, binary, model, prompt)
            while True:
                try:
                    result = future.result(timeout=8)
                    break
                except TimeoutError:
                    commit_lease(engine, lease, heartbeat=True)
        steps = [obs.step() for obs in snapshot.steps]
        summary = {
            "model": MODEL,
            "prompt_hash": sha256(prompt.encode()).hexdigest(),
            "contract": "snapshot/v1",
            "observations": [
                {
                    "id": sha256(
                        json.dumps(o.step(), sort_keys=True).encode()
                    ).hexdigest(),
                    "tool": o.query.tool,
                    "content_hash": sha256(o.content.encode()).hexdigest(),
                    "query_hash": sha256(
                        o.query.model_dump_json().encode()
                    ).hexdigest(),
                }
                for o in snapshot.steps
            ],
            "prediction": result.prediction.model_dump(),
        }
        commit_lease(engine, lease, evidence=json.dumps(summary, sort_keys=True))
        return result, {
            "steps": steps,
            "final_answer": {"top_3_predictions": [result.prediction.model_dump()]},
        }
    except ReplayError:
        commit_lease(engine, lease, failed=True)
        raise
