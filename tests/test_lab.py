import json
import secrets
import socket
import threading
import time
from contextlib import ExitStack
from http.client import HTTPConnection
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from lab.app import RECEIPT, create
from resurge.api import create_app
from resurge.broker import Denied, Journal, Proposal, rollback_grant, sign
from resurge.detection import Stream
from resurge.storage import database
from resurge.telemetry import NAMESPACE, SERVICES, Incomplete, investigate, observe
from scripts.evaluate_detection import dataset, reference


class Reader:
    def __init__(self):
        self.data = {s: [] for s in SERVICES}

    def write(self, event):
        self.data[event["service"]].append(event)

    def read(self, namespace, service, limit):
        assert namespace == NAMESPACE and service in SERVICES and limit <= 32768
        return b"\n".join(json.dumps(row).encode() for row in self.data[service])


def get(server, path):
    connection = HTTPConnection(*server.server_address, timeout=5)
    try:
        connection.request("GET", path)
        response = connection.getresponse()
        return response.status, response.read()
    finally:
        connection.close()


@pytest.fixture
def lab_stack():
    logs = Reader()
    with ExitStack() as stack:
        servers = {}
        target = None
        for service in reversed(SERVICES):
            server = stack.enter_context(
                create(service, ("127.0.0.1", 0), write=logs.write, downstream=target)
            )
            thread = threading.Thread(
                target=server.serve_forever, args=(0.05,), daemon=True
            )
            thread.start()
            stack.callback(thread.join, 2)
            stack.callback(server.shutdown)
            target = server.server_address
            servers[service] = server
        yield servers, logs


def test_idle_client_does_not_block_readiness(lab_stack):
    server = lab_stack[0]["payment"]
    with socket.create_connection(server.server_address, timeout=1):
        client = HTTPConnection(*server.server_address, timeout=1)
        try:
            client.request("GET", "/ready")
            assert client.getresponse().read() == b'{"ready":true}'
        finally:
            client.close()


def test_disconnect_counted_without_traceback(lab_stack, monkeypatch, capsys):
    servers, _ = lab_stack
    server = servers["payment"]
    with monkeypatch.context() as patch:

        def disconnect(*args):
            raise BrokenPipeError

        patch.setattr(server, "RequestHandlerClass", disconnect)
        server.finish_request(None, None)
    assert b"resurge_peer_disconnects_total 1.0" in get(server, "/metrics")[1]
    assert not capsys.readouterr().err


@pytest.mark.parametrize("repeat", range(3))
@pytest.mark.parametrize("fault", ["outage", "config", "latency", "pressure"])
def test_reset(lab_stack, monkeypatch, fault, repeat):
    servers, _ = lab_stack
    payment = servers["payment"]
    handler = payment.RequestHandlerClass
    model = reference(list(dataset()))
    stream = Stream(model)

    def sample(seq, expected):
        start = time.monotonic()
        code, body = get(servers["gateway"], "/transaction")
        ms = (time.monotonic() - start) * 1000
        assert code == expected
        assert json.loads(body)["receipt"] == (RECEIPT if code == 200 else None)
        point = (float(code != 200), ms, float(ms > 250))
        print("measured", fault, repeat, seq, point, model.scores(point))
        return stream.alert(seq, point, 0, start + 3)

    assert not sample(0, 200)
    with ExitStack() as stack:
        patch = stack.enter_context(monkeypatch.context())
        original = handler.do_GET

        def inject(self):
            if fault == "latency":
                time.sleep(0.32)
                return original(self)
            if fault == "config":
                return self.reply(200, b'{"receipt":{"currency":"INVALID"}}')
            return self.reply(503, b"{}")

        if fault == "pressure":
            for _ in range(4):
                assert payment.slots.acquire(timeout=1)
                stack.callback(payment.slots.release)
        else:
            patch.setattr(handler, "do_GET", inject)
        assert [sample(i, 200 if fault == "latency" else 503) for i in (1, 2, 3)] == [
            False,
            True,
            True,
        ]
    assert not sample(4, 200)
    assert not sample(5, 200)


@pytest.mark.parametrize("failure", ["none", "timeout", "still_unhealthy"])
def test_independent_fixture_rollback(lab_stack, monkeypatch, tmp_path, failure):
    servers, _ = lab_stack

    def healthy():
        code, body = get(servers["gateway"], "/transaction")
        return code == 200 and json.loads(body)["receipt"] == RECEIPT

    assert healthy()
    handler = servers["payment"].RequestHandlerClass
    baseline = handler.do_GET

    def broken(self):
        self.reply(503, b"{}")

    now = int(time.time())
    p = Proposal(
        scenario="payment-selector-drift-v1",
        cluster="resurge-000000000001",
        scope="resurge-lab",
        target="Service/payment",
        action="sync-pinned-payment",
        actor="lab-operator",
        executor="lab-sync",
        verifier="reject-control-v1",
        revision="a" * 40,
        uid=str(uuid4()),
        app_uid=str(uuid4()),
        version="1",
        evidence="f" * 64,
        issued=now,
        expires=now + 120,
    )
    journal = Journal(tmp_path / "scratch")
    key = secrets.token_bytes(32)
    monkeypatch.setattr(handler, "do_GET", broken)
    assert not healthy()
    fence = journal.dispatch(p, sign(p, key), key, lambda: p, lambda: None)
    assert not healthy()
    attempts = []

    def revert():
        attempts.append(1)
        if failure == "timeout":
            raise TimeoutError
        if failure == "none":
            monkeypatch.setattr(handler, "do_GET", baseline)

    with pytest.raises(Denied):
        journal.rollback_fixture(p, fence, sign(p, key), key, revert, healthy)
    grant = rollback_grant(p, fence, key)
    if failure == "timeout":
        with pytest.raises(TimeoutError):
            journal.rollback_fixture(p, fence, grant, key, revert, healthy)
    else:
        journal.rollback_fixture(p, fence, grant, key, revert, healthy)
    with pytest.raises(Denied):
        journal.rollback_fixture(p, fence, grant, key, revert, healthy)
    assert attempts == [1]
    assert journal.stop() == ("rolled_back" if failure == "none" else "escalated")
    assert healthy() == (failure == "none")


def test_transaction(lab_stack):
    servers, logs = lab_stack
    code, body = get(servers["gateway"], "/transaction")
    data = json.loads(body)
    assert code == 200 and data["receipt"] == RECEIPT
    trace = data["trace"]
    for server in servers.values():
        assert get(server, "/ready")[0] == 200
        assert get(server, "/bad")[0] == 404
        assert trace.encode() in get(server, "/metrics")[1]
    finding = investigate(logs, NAMESPACE, trace)
    assert json.loads(finding.summary())["edges"] == [
        ["gateway", "checkout"],
        ["checkout", "payment"],
    ]
    servers["payment"].shutdown()
    servers["payment"].server_close()
    status, body = get(servers["gateway"], "/transaction")
    assert status == 503 and json.loads(body)["receipt"] is None
    with pytest.raises(Incomplete):
        investigate(logs, NAMESPACE, json.loads(body)["trace"])


@pytest.mark.parametrize(
    "problem",
    [
        "missing",
        "stale",
        "future",
        "parent",
        "duplicate",
        "oversize",
        "secret",
        "malformed",
        "scope",
        "trace",
    ],
)
def test_bad_telemetry(lab_stack, problem):
    servers, logs = lab_stack
    trace = json.loads(get(servers["gateway"], "/transaction")[1])["trace"]
    rows = logs.data["payment"]
    if problem == "missing":
        rows.pop()
    if problem == "stale":
        rows[0]["timestamp"] -= 180
    if problem == "future":
        rows[0]["timestamp"] += 60
    if problem == "parent":
        rows[0]["parent"] = "0" * 16
    if problem == "duplicate":
        rows.append(rows[0])
    if problem == "oversize":
        rows[0]["junk"] = "x" * 33000
    if problem == "secret":
        rows[0]["extra"] = "private"
    if problem == "malformed":
        rows[0]["status"] = "bad"
    with pytest.raises(Incomplete):
        investigate(
            logs,
            "other" if problem == "scope" else NAMESPACE,
            "bad" if problem == "trace" else trace,
        )


def test_integrated_observation(lab_stack, monkeypatch):
    servers, logs = lab_stack
    trace = json.loads(get(servers["gateway"], "/transaction")[1])["trace"]
    monkeypatch.setenv("RESURGE_SCOPE", NAMESPACE)
    monkeypatch.setenv("RESURGE_OPERATOR", "o" * 32)
    engine = database()
    with TestClient(create_app(engine)) as client:
        client.headers.update(
            {"Authorization": "Bearer " + "o" * 32, "X-Scope": NAMESPACE}
        )
        for valid in [True, False]:
            response = client.post(
                "/v1/incidents",
                headers={"Idempotency-Key": uuid4().hex},
                json={"fingerprint": uuid4().hex, "severity": 1},
            )
            uid = UUID(response.json()["id"])
            if valid:
                observe(engine, uid, NAMESPACE, logs, trace)
            else:
                logs.data["checkout"].clear()
                with pytest.raises(Incomplete):
                    observe(engine, uid, NAMESPACE, logs, trace)
            path = f"/v1/incidents/{uid}"
            assert client.get(path).json()["state"] == (
                "diagnosed" if valid else "escalated"
            )
            assert len(client.get(path + "/evidence").json()) == int(valid)
    engine.dispose()
