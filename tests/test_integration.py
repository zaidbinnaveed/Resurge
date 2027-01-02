"""Requires an isolated database with no other concurrent workers."""

import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.exc import OperationalError, ProgrammingError

from resurge import replay_jobs
from resurge.api import create_app
from resurge.replay import ReplayError
from resurge.storage import Conflict, database
from resurge.worker import claim, commit_lease


@pytest.fixture
def lab():
    engine = database()
    with TestClient(create_app(engine)) as client:
        client.headers.update(
            {
                "Authorization": "Bearer " + os.environ["RESURGE_OPERATOR"],
                "X-Scope": os.environ["RESURGE_SCOPE"],
            }
        )
        yield client, engine
    engine.dispose()


def create(client):
    key = uuid4().hex
    data = {"fingerprint": key, "severity": 1}
    headers = {"Idempotency-Key": key}
    response = client.post("/v1/incidents", json=data, headers=headers)
    assert response.status_code == 201, response.text
    assert (
        client.post("/v1/incidents", json=data, headers=headers).json()
        == response.json()
    )
    assert (
        client.post(
            "/v1/incidents", json={**data, "severity": 2}, headers=headers
        ).status_code
        == 409
    )
    return "/v1/incidents/" + response.json()["id"]


def test_api_contract(lab):
    client, _ = lab
    expected = Path(__file__).parent / "contracts" / "openapi.json"
    assert client.app.openapi() == json.loads(expected.read_text(encoding="utf8"))


def test_alert_bounds_and_deduplication(lab):
    client, _ = lab
    fingerprint = uuid4().hex * 4
    alert = {"fingerprint": fingerprint, "severity": 5}
    headers = {"Idempotency-Key": uuid4().hex * 3}
    created = client.post("/v1/incidents", json=alert, headers=headers)
    assert created.status_code == 201
    assert (
        client.post(
            "/v1/incidents", json=alert, headers={"Idempotency-Key": uuid4().hex}
        ).status_code
        == 409
    )
    for key in ("", "k" * 97):
        assert (
            client.post(
                "/v1/incidents", json=alert, headers={"Idempotency-Key": key}
            ).status_code
            == 422
        )
    audit = client.get("/v1/incidents/" + created.json()["id"] + "/audit")
    assert fingerprint not in audit.text
    assert headers["Idempotency-Key"] not in audit.text


def enqueue(client, path):
    response = client.post(
        path + "/diagnostic-runs", headers={"Idempotency-Key": uuid4().hex}
    )
    assert response.status_code == 202
    return response.json()["id"]


def test_database_outage_and_recovery(lab, monkeypatch):
    client, engine = lab
    path = create(client)

    def offline():
        raise OperationalError("SELECT", {}, RuntimeError("private-db-detail"))

    with monkeypatch.context() as patch:
        patch.setattr(engine, "connect", offline)
        assert client.get("/health/live").status_code == 200
        for url in ("/health/ready", path):
            result = client.get(url)
            assert result.status_code == 503
            assert result.json() == {
                "type": "about:blank",
                "title": "Request rejected",
                "status": 503,
            }
            assert UUID(result.headers["X-Request-ID"])
    # Break a real idle connection after returning it to this fixture's pool.
    with engine.connect() as db:
        driver = db.connection.driver_connection
    driver.close()
    assert client.get("/health/ready").status_code == 200
    assert client.get(path).status_code == 200


def test_access(lab):
    client, _ = lab
    assert client.post("/v1/incidents", content=b"a" * 4097).status_code == 413
    for route in ("live", "ready"):
        assert client.get("/health/" + route).status_code == 200
    assert (
        client.get("/v1/incidents", headers={"Authorization": "invalid"}).status_code
        == 401
    )
    assert client.get("/v1/incidents", headers={"X-Scope": "other"}).status_code == 403
    assert (
        client.post(
            "/v1/incidents",
            headers={"Authorization": "Bearer " + os.environ["RESURGE_AUDITOR"]},
        ).status_code
        == 403
    )
    for body in (
        {},
        {"severity": 0},
        {"severity": True, "fingerprint": "test"},
        {"severity": 1, "fingerprint": "a" * 129},
        {"severity": 1, "fingerprint": "unsafe", "extra": "sensitive"},
    ):
        result = client.post(
            "/v1/incidents", json=body, headers={"Idempotency-Key": "test"}
        )
        assert result.status_code == 422
        assert "sensitive" not in result.text
    assert client.get("/v1/incidents?limit=101").status_code == 422
    create(client)
    create(client)
    first = client.get("/v1/incidents?limit=1").json()[0]
    assert (
        client.get(f"/v1/incidents?cursor={first['cursor']}").json()[0]["cursor"]
        > first["cursor"]
    )


def test_restart(lab):
    client, engine = lab
    path = create(client)
    job = enqueue(client, path)
    with ThreadPoolExecutor(max_workers=2) as pool:
        leases = [x for x in pool.map(claim, [engine, engine]) if x]
    assert len(leases) == 1
    stale = leases[0]
    assert str(stale.job) == job
    commit_lease(engine, stale, heartbeat=True)
    with engine.begin() as db:
        db.execute(
            text("UPDATE jobs SET lease_until=now()-interval '1 second' WHERE id=:id"),
            {"id": job},
        )
    engine.dispose()
    current = claim(engine)
    assert current and current.generation == 2
    with pytest.raises(Conflict):
        commit_lease(engine, stale)
    commit_lease(engine, current)
    with pytest.raises(Conflict):
        commit_lease(engine, current)
    assert client.get("/v1/diagnostic-runs/" + job).json()["status"] == "completed"
    assert client.get(path).json()["state"] == "diagnosed"
    assert len(client.get(path + "/evidence").json()) == 1
    assert [r["event"] for r in client.get(path + "/audit").json()] == [
        "detected",
        "triaged",
        "investigating",
        "diagnosed",
    ]


def test_cancel(lab):
    client, engine = lab
    path = create(client)
    enqueue(client, path)
    lease = claim(engine)
    assert lease
    assert (
        client.post(
            path + "/cancel", headers={"Idempotency-Key": uuid4().hex}
        ).status_code
        == 200
    )
    with pytest.raises(Conflict):
        commit_lease(engine, lease)
    assert client.get(path).json()["state"] == "cancelled"
    assert client.get(path + "/evidence").json() == []


def test_audit_role(lab):
    _, engine = lab
    for sql in (
        "DELETE FROM audit WHERE false",
        "UPDATE audit SET event='bad' WHERE false",
    ):
        with pytest.raises(ProgrammingError) as error, engine.begin() as db:
            db.execute(text(sql))
        assert error.value.orig.sqlstate == "42501"


def test_crashed_worker(lab):
    client, engine = lab
    path = create(client)
    job = enqueue(client, path)
    code = """import os
from resurge.worker import claim, database
lease=claim(database())
assert lease
os._exit(23)
"""
    assert (
        subprocess.run([sys.executable, "-c", code], timeout=10, check=False).returncode
        == 23
    )
    assert client.get(path).json()["state"] == "investigating"
    with engine.begin() as db:
        db.execute(
            text("UPDATE jobs SET lease_until=now()-interval '1 second' WHERE id=:id"),
            {"id": job},
        )
    subprocess.run([sys.executable, "-m", "resurge.worker"], check=True, timeout=10)
    assert client.get(path).json()["state"] == "diagnosed"
    assert len(client.get(path + "/evidence").json()) == 1


def test_rollback_reservation(lab):
    client, _ = lab
    path = create(client)
    enqueue(client, path)
    headers = {"Idempotency-Key": uuid4().hex}
    assert client.post(path + "/diagnostic-runs", headers=headers).status_code == 409
    assert client.post(path + "/cancel", headers=headers).status_code == 200
    assert client.get(path).json()["state"] == "cancelled"


def test_replay_fencing(lab, tmp_path):
    client, engine = lab
    path = create(client)
    uid = UUID(path.rsplit("/", 1)[1])
    with pytest.raises(Conflict):
        replay_jobs.enqueue(engine, uid, "other", "d14")
    job = replay_jobs.enqueue(engine, uid, os.environ["RESURGE_SCOPE"], "d14")
    assert claim(engine, job=job) is None
    lease = claim(engine, snapshot="d14", job=job)
    assert lease
    with pytest.raises(Conflict):
        commit_lease(engine, lease)
    with engine.begin() as db:
        db.execute(
            text("UPDATE jobs SET lease_until=now()-interval '1 minute' WHERE id=:id"),
            {"id": job},
        )
    engine.dispose()
    current = claim(engine, snapshot="d14", job=job)
    assert current and current.generation == 2
    with pytest.raises(Conflict):
        commit_lease(engine, lease, failed=True)
    with pytest.raises(ReplayError, match="unavailable"):
        replay_jobs.execute(engine, current, tmp_path, tmp_path, tmp_path)
    assert client.get(path).json()["state"] == "escalated"
    assert client.get(path + "/evidence").json() == []


@pytest.mark.parametrize("code", ["invalid_output", "timeout", "budget"])
def test_replay_model_failure(lab, tmp_path, monkeypatch, code):
    client, engine = lab
    path = create(client)
    uid = UUID(path.rsplit("/", 1)[1])
    job = replay_jobs.enqueue(engine, uid, os.environ["RESURGE_SCOPE"], "d22")
    lease = claim(engine, snapshot="d22", job=job)
    assert lease

    class Fixture:
        def prompt(self):
            return "local fixture"

    def fail(*args):
        raise ReplayError(code)

    monkeypatch.setattr(replay_jobs, "Snapshot", lambda *_: Fixture())
    monkeypatch.setattr(replay_jobs, "infer", fail)
    with pytest.raises(ReplayError, match=code):
        replay_jobs.execute(engine, lease, tmp_path, tmp_path, tmp_path)
    assert client.get("/v1/diagnostic-runs/" + str(job)).json()["status"] == "failed"
    assert client.get(path + "/evidence").json() == []
    assert [row["event"] for row in client.get(path + "/audit").json()][-2:] == [
        "insufficient_evidence",
        "escalated",
    ]
