"""Run only against the isolated lab. Uses no administrator kubeconfig."""

import json
import os
import subprocess
import sys
import time
from http.client import HTTPConnection
from pathlib import Path
from urllib.parse import urlencode
from uuid import UUID

from fastapi.testclient import TestClient

from resurge.api import create_app
from resurge.bedi_live import investigate_alert, persist
from resurge.detection import Stream, load
from resurge.storage import database
from resurge.telemetry import MAX_BYTES, NAMESPACE, SERVICES, Incomplete, observe


class PodLogs:
    def read(self, namespace: str, service: str, limit: int) -> bytes:
        if (
            namespace != NAMESPACE
            or service not in SERVICES
            or not 0 < limit <= MAX_BYTES
        ):
            raise Incomplete("scope")
        try:
            result = subprocess.run(
                [
                    "kubectl",
                    "--context=reader",
                    "--request-timeout=3s",
                    "-n",
                    NAMESPACE,
                    "logs",
                    "deployment/" + service,
                    "-c",
                    "app",
                    "--tail=64",
                    "--since=90s",
                    f"--limit-bytes={limit}",
                ],
                env={
                    "PATH": os.environ["PATH"],
                    "KUBECONFIG": os.environ["LAB_READER"],
                },
                timeout=5,
                capture_output=True,
                check=True,
            )
        except (subprocess.TimeoutExpired, subprocess.CalledProcessError) as exc:
            raise Incomplete("read_denied_or_unavailable") from exc
        return result.stdout


def query(route, params):
    conn = HTTPConnection("127.0.0.1", 19090, timeout=3)
    try:
        conn.request("GET", "/api/v1/" + route + "?" + urlencode(params))
        response = conn.getresponse()
        data = response.read(65537)
        if response.status != 200 or len(data) > 65536:
            raise RuntimeError("scrape query failed")
        return json.loads(data)["data"]
    finally:
        conn.close()


def check_metrics(trace):
    for _ in range(12):
        health = query("query", {"query": 'up{job="synthetic"}'})["result"]
        examples = query(
            "query_exemplars",
            {
                "query": 'resurge_transactions_total{job="synthetic",status="200"}',
                "start": int(time.time()) - 90,
                "end": int(time.time()) + 1,
            },
        )
        correlated = {
            row["seriesLabels"]["service"]
            for row in examples
            if any(e["labels"].get("trace_id") == trace for e in row["exemplars"])
        }
        if (
            len(health) == 3
            and all(item["value"][1] == "1" for item in health)
            and correlated == set(SERVICES)
        ):
            print("three live scrape targets and correlated transaction exemplars")
            return
        time.sleep(2)
    raise RuntimeError("missing correlated metrics")


def main(mode):
    if mode not in {"healthy", "unavailable", "restored"}:
        raise ValueError("invalid mode")
    probe = json.load(sys.stdin)
    assert probe["mode"] == mode
    trace = probe["trace"]
    digest = "9ed26b78df3cad58a1816239285c5ed72a427b89a3073c2e2bb745c35d05b26c"
    detector = Stream(
        load(Path(f"artifacts/p04-model-{digest}.json").read_bytes(), digest)
    )
    alerts = []
    for seq, (code, ms) in enumerate(probe["samples"]):
        point = (float(code >= 500), ms, float(ms > 250))
        if detector.alert(seq, point, 0, time.monotonic() + 1):
            alerts.append(seq)
    print("P04 probe", mode, probe["samples"], "alerts", alerts)
    assert alerts == ([1, 2] if mode == "unavailable" else [])
    if mode != "unavailable":
        check_metrics(trace)
    engine = database()
    with TestClient(create_app(engine)) as client:
        client.headers.update(
            {
                "Authorization": "Bearer " + os.environ["RESURGE_OPERATOR"],
                "X-Scope": NAMESPACE,
            }
        )
        denied = client.get("/v1/incidents", headers={"X-Scope": "unrelated"})
        assert denied.status_code == 403
        # Healthy P03 observations are explicit operator controls.
        key = ("gateway-" if alerts else "control-") + trace
        ids = set()
        for _ in alerts or [None]:
            response = client.post(
                "/v1/incidents",
                headers={"Idempotency-Key": key},
                json={"fingerprint": key, "severity": 1},
            )
            response.raise_for_status()
            ids.add(UUID(response.json()["id"]))
        assert len(ids) == 1
        uid = ids.pop()
        if alerts:
            event = investigate_alert(PodLogs(), trace, time.monotonic() + 8)
            assert len(json.loads(event)["refs"]) == 2
            persist(engine, uid, event)
            assert client.get(f"/v1/incidents/{uid}/audit").json()[-1]["event"] == event
            print("P05 grounded abstention", event)
        try:
            observe(engine, uid, NAMESPACE, PodLogs(), trace)
        except Incomplete as error:
            if mode != "unavailable" or str(error) != "invalid_or_stale":
                raise
        path = f"/v1/incidents/{uid}"
        expected = "escalated" if mode == "unavailable" else "diagnosed"
        assert client.get(path).json()["state"] == expected
        assert client.get(path + "/audit").json()[-1]["event"] == expected
        records = client.get(path + "/evidence").json()
        if mode == "unavailable":
            assert records == []
        else:
            assert len(records) == 1 and records[0]["source"] == "observe-v1"
            summary = json.loads(records[0]["summary"])
            assert summary["trace"] == trace
            assert summary["edges"] == [
                ["gateway", "checkout"],
                ["checkout", "payment"],
            ]
        print("observation", mode, expected, "evidence", len(records))
    engine.dispose()


if __name__ == "__main__":
    main(sys.argv[1])
