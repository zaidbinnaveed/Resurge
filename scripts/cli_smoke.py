"""Run with an isolated DB and a free loopback port. Exercise real processes."""

import json
import os
import socket
import subprocess
import sys
import time
from statistics import median
from uuid import uuid4

import httpx2
import psutil


def invoke(*args: str) -> dict | list:
    return json.loads(
        subprocess.check_output(
            [sys.executable, "-m", "resurge.cli", *args], timeout=20
        )
    )


def measure_reads(pid: int, uid: str) -> None:
    process = psutil.Process(pid)
    path = f"/v1/incidents/{uid}"
    headers = {
        "Authorization": "Bearer " + os.environ["RESURGE_AUDITOR"],
        "X-Scope": os.environ["RESURGE_SCOPE"],
    }
    samples = []
    request_ids = set()
    with httpx2.Client(
        base_url="http://127.0.0.1:8000", trust_env=False, timeout=6
    ) as client:
        if client.get(path).status_code != 401:
            raise RuntimeError("anonymous read was not rejected")
        denied = client.post(
            path + "/cancel", headers={**headers, "Idempotency-Key": uuid4().hex}
        )
        if denied.status_code != 403:
            raise RuntimeError("auditor write was not rejected")
        client.get("/health/ready").raise_for_status()
        before = process.cpu_times()
        rss = process.memory_info().rss
        for _ in range(100):
            start = time.perf_counter_ns()
            response = client.get(path, headers=headers)
            samples.append((time.perf_counter_ns() - start) / 1e6)
            response.raise_for_status()
            if response.json()["state"] != "diagnosed":
                raise RuntimeError("unexpected incident state")
            request_ids.add(response.headers["X-Request-ID"])
            rss = max(rss, process.memory_info().rss)
        after = process.cpu_times()
    if len(request_ids) != len(samples):
        raise RuntimeError("reused request ID")
    cpu = after.user + after.system - before.user - before.system
    print(
        f"P08 serial_reads={len(samples)} median_ms={median(samples):.3f} "
        f"p95_ms={sorted(samples)[94]:.3f} max_ms={max(samples):.3f} "
        f"server_cpu_s={cpu:.3f} max_sampled_rss_bytes={rss}"
    )


def main() -> None:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 8000))
    server = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "resurge.api:create_app",
            "--factory",
            "--host",
            "127.0.0.1",
            "--no-access-log",
        ]
    )
    try:
        for _ in range(100):
            if server.poll() is not None:
                raise RuntimeError("server exited")
            try:
                with socket.create_connection(("127.0.0.1", 8000), timeout=0.2):
                    break
            except OSError:
                time.sleep(0.1)
        else:
            raise TimeoutError
        start = time.perf_counter()
        uid = invoke("create", uuid4().hex, "--key", uuid4().hex)["id"]
        invoke("run", uid, "--key", uuid4().hex)
        for _ in range(2):
            subprocess.run(
                [sys.executable, "-m", "resurge.worker"], check=True, timeout=20
            )
        if invoke("show", uid)["state"] != "diagnosed":
            raise RuntimeError("diagnosis failed")
        if len(invoke("evidence", uid)) != 1 or len(invoke("audit", uid)) != 4:
            raise RuntimeError("unexpected evidence or audit count")
        print(
            f"CLI replay passed elapsed_ms={(time.perf_counter() - start) * 1000:.1f}"
        )
        measure_reads(server.pid, uid)
    finally:
        server.terminate()
        server.wait(timeout=10)


if __name__ == "__main__":
    main()
