"""Development-only smoke. Run sequentially against a dedicated P01 test DB."""

import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from threading import Event, Thread
from uuid import UUID, uuid4

import psutil
from fastapi.testclient import TestClient

from resurge.api import create_app
from resurge.replay import BINARY, MODEL, NS, ReplayError
from resurge.replay_jobs import enqueue, execute
from resurge.storage import database
from resurge.worker import claim


def sample(stop, metrics):
    owner = psutil.Process()
    while not stop.is_set():
        metrics["min_available"] = min(
            metrics["min_available"], psutil.virtual_memory().available
        )
        for child in owner.children(recursive=True):
            try:
                if child.name().lower() == "llama-completion.exe":
                    memory = child.memory_info()
                    metrics["peak_rss"] = max(
                        metrics["peak_rss"], getattr(memory, "peak_wset", memory.rss)
                    )
                    cpu = child.cpu_times()
                    metrics["cpu_seconds"] = max(
                        metrics["cpu_seconds"], cpu.user + cpu.system
                    )
            except psutil.NoSuchProcess:
                continue
        stop.wait(0.1)


def score(case, trace):
    env = {
        k: os.environ[k]
        for k in ("SystemRoot", "WINDIR", "TMPDIR", "TEMP", "TMP")
        if k in os.environ
    }
    result = subprocess.run(
        [sys.executable, "-I", "scripts/score_replay.py"],
        env=env,
        input=json.dumps({"id": case, "trace": trace}).encode(),
        capture_output=True,
        check=True,
        timeout=30,
    )
    return json.loads(result.stdout)


def main():
    engine = database()
    binary = Path(os.getenv("RESURGE_BINARY", "artifacts/llama/llama-completion.exe"))
    model = Path(os.getenv("RESURGE_MODEL", "artifacts/qwen.gguf"))
    scope = os.environ["RESURGE_SCOPE"]
    session = uuid4().hex
    output = Path("artifacts") / f"replay-{session}.jsonl"
    print(output, flush=True)
    with (
        TestClient(create_app(engine)) as client,
        output.open("x", encoding="utf8") as stream,
    ):
        client.headers.update(
            {
                "Authorization": "Bearer " + os.environ["RESURGE_OPERATOR"],
                "X-Scope": scope,
            }
        )
        for case in NS:
            incident = client.post(
                "/v1/incidents",
                headers={"Idempotency-Key": uuid4().hex},
                json={"fingerprint": uuid4().hex, "severity": 1},
            )
            incident.raise_for_status()
            uid = UUID(incident.json()["id"])
            job = enqueue(engine, uid, scope, case)
            lease = claim(engine, snapshot=case, job=job)
            assert lease
            stats = {
                "peak_rss": 0,
                "min_available": psutil.virtual_memory().available,
                "cpu_seconds": 0,
            }
            stop = Event()
            thread = Thread(target=sample, args=(stop, stats))
            thread.start()
            start = time.monotonic()
            report = {
                "status": "failed",
                "case": case,
                "session": session,
                "model": MODEL,
                "binary": BINARY,
                "profile": stats,
                "seed": 17,
                "context": 2048,
                "generation_limit": 96,
                "job": str(job),
            }
            try:
                result, trace = execute(
                    engine, lease, Path("artifacts/cloud/observations"), binary, model
                )
                report.update(
                    {
                        "seconds": result.seconds,
                        "prompt_tokens": result.prompt_tokens,
                        "generated_tokens": result.generated_tokens,
                        "trace_hash": hashlib.sha256(
                            json.dumps(trace, sort_keys=True).encode()
                        ).hexdigest(),
                    }
                )
                scores = score(case, trace)
                assert score(case, trace) == scores
                audit = client.get(f"/v1/incidents/{uid}/audit").json()
                evidence = client.get(f"/v1/incidents/{uid}/evidence").json()
                assert audit[-1]["event"] == "diagnosed"
                assert len(evidence) == 1 and evidence[0]["source"] == "cloudops-dev-v1"
                stored = json.loads(evidence[0]["summary"])
                assert stored["contract"] == "snapshot/v1"
                assert [item["id"] for item in stored["observations"]] == [
                    hashlib.sha256(
                        json.dumps(step, sort_keys=True).encode()
                    ).hexdigest()
                    for step in trace["steps"]
                ]
                report["prompt_hash"] = stored["prompt_hash"]
                assert stats["peak_rss"] > 0
                report.update({"metrics": scores, "status": "scored"})
            except ReplayError as exc:
                report["status"] = str(exc)
                raise
            finally:
                stop.set()
                thread.join()
                report["wall_seconds"] = time.monotonic() - start
                line = json.dumps(report, sort_keys=True)
                print(line, flush=True)
                print(line, file=stream, flush=True)


if __name__ == "__main__":
    main()
