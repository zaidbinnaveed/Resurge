"""Repeat the real development adapter in a local test DB and compare provenance."""

import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from uuid import uuid4


def main():
    if not os.environ.get("RESURGE_DB"):
        raise RuntimeError("configure a disposable local test database")
    if sys.flags.optimize:
        raise RuntimeError("run with assertions enabled")
    python = sys.executable
    env = {
        k: v
        for k, v in os.environ.items()
        if k in ("SystemRoot", "WINDIR", "TEMP", "TMP", "TMPDIR")
    }
    subprocess.run(
        [python, "-I", "scripts/check_parity.py"], env=env, check=True, timeout=180
    )
    runs = []
    fingerprints = []
    for _ in range(2):
        raw = subprocess.check_output([python, "scripts/replay_smoke.py"], timeout=360)
        lines = raw.decode().splitlines()
        path = Path(lines[0])
        data = path.read_bytes()
        rows = [json.loads(line) for line in data.splitlines()]
        if [r["case"] for r in rows] != ["d14", "d22"] or any(
            r["status"] != "scored" for r in rows
        ):
            raise ValueError("incomplete smoke")
        runs.append(
            {"artifact": path.as_posix(), "sha256": hashlib.sha256(data).hexdigest()}
        )
        fingerprints.append(
            [
                {
                    k: row[k]
                    for k in (
                        "case",
                        "prompt_hash",
                        "trace_hash",
                        "model",
                        "binary",
                        "metrics",
                        "prompt_tokens",
                        "generated_tokens",
                    )
                }
                for row in rows
            ]
        )
    report = {
        "runs": runs,
        "equal": fingerprints[0] == fingerprints[1],
        "time": time.time(),
        "manifests": {
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(Path("research/manifests").glob("*.json"))
        },
    }
    output = Path("artifacts") / f"verify-{uuid4().hex}.json"
    output.write_text(json.dumps(report, sort_keys=True, indent=2), encoding="utf8")
    print(output, report)
    if not report["equal"]:
        raise RuntimeError("replay drift")


if __name__ == "__main__":
    main()
