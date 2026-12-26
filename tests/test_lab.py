import json
import socket
import threading
from contextlib import ExitStack
from http.client import HTTPConnection
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from lab.app import RECEIPT, create
from resurge.api import create_app
from resurge.storage import database
from resurge.telemetry import NAMESPACE, SERVICES, Incomplete, investigate, observe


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
