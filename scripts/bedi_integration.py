"""Sequential integration against a disposable local test DB only."""

import json
import os
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from uuid import UUID, uuid4

from bedi_smoke import run
from fastapi.testclient import TestClient
from replay_smoke import score
from sqlalchemy.engine import make_url

from resurge.api import create_app
from resurge.detection import Stream, load
from resurge.replay import NS
from resurge.replay_jobs import enqueue
from resurge.storage import database, record
from resurge.worker import claim, commit_lease


def main():
    url = make_url(os.environ["RESURGE_DB"])
    if (
        url.host != "127.0.0.1"
        or url.port != 55329
        or url.query
        or os.environ["RESURGE_SCOPE"] != "lab"
    ):
        raise RuntimeError("local test instance required")
    engine = database()
    digest = "9ed26b78df3cad58a1816239285c5ed72a427b89a3073c2e2bb745c35d05b26c"
    model = load(Path(f"artifacts/p04-model-{digest}.json").read_bytes(), digest)
    sealed = []
    with (
        TestClient(create_app(engine)) as client,
        ThreadPoolExecutor(max_workers=1) as pool,
    ):
        client.headers.update(
            {
                "Authorization": "Bearer " + os.environ["RESURGE_OPERATOR"],
                "X-Scope": "lab",
            }
        )
        for case in NS:
            detector = Stream(model)
            ids = set()
            key = uuid4().hex
            for i, error in enumerate([0.0, 1.0, 1.0, 1.0]):
                if detector.alert(i, (error, 80.0, 0.0), 0, time.monotonic() + 1):
                    response = client.post(
                        "/v1/incidents",
                        headers={"Idempotency-Key": key},
                        json={"fingerprint": key, "severity": 1},
                    )
                    response.raise_for_status()
                    ids.add(UUID(response.json()["id"]))
            assert len(ids) == 1
            uid = ids.pop()
            job = enqueue(engine, uid, "lab", case)
            lease = claim(engine, snapshot=case, job=job)
            assert lease
            future = pool.submit(run, case, "ungated")
            while True:
                try:
                    audit, outputs, steps = future.result(timeout=8)
                    break
                except TimeoutError:
                    if future.done():
                        audit, outputs, steps = future.result()
                        break
                    commit_lease(engine, lease, heartbeat=True)
            prediction = outputs["exploratory_v2"]
            event = json.dumps(
                {"audit": audit, "prediction": prediction}, sort_keys=True
            )
            commit_lease(
                engine,
                lease,
                failed=prediction is None,
                evidence=event if prediction else None,
            )
            with engine.begin() as db:
                record(db, uid, "bedi-v2", event)
            path = f"/v1/incidents/{uid}"
            assert client.get(path + "/audit").json()[-1]["event"] == event
            state = client.get(path).json()["state"]
            assert state == ("diagnosed" if prediction else "escalated")
            print(case, uid, state, audit.get("strict_reason"), flush=True)
            sealed.append((case, steps, prediction, audit))
    engine.dispose()
    for case, steps, prediction, audit in sealed:
        print(
            case,
            score(
                case,
                {
                    "steps": steps,
                    "final_answer": {"top_3_predictions": [prediction]}
                    if prediction
                    else None,
                },
            ),
        )
        assert "error" not in audit


if __name__ == "__main__":
    main()
