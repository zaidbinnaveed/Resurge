"""Private evaluator-side control cases. No model, agent modules or DB access."""

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path


def main():
    manifest = json.loads(Path("research/manifests/development.json").read_bytes())
    for case in manifest["smoke"]:
        key = f"{case}/milestone.json"
        data = (Path("artifacts/cloud/labels") / key).read_bytes()
        if hashlib.sha256(data).hexdigest() != manifest["hashes"][key]:
            raise ValueError("annotation integrity")
        answer = json.loads(data)["result"]
        truth = {field: answer[field] for field in ("fault_object", "root_cause")}
        for expected in [(0, 0), (0, 1), (1, 0), (1, 1)]:
            candidate = {
                field: truth[field] if ok else "__control_wrong__"
                for field, ok in zip(truth, expected, strict=True)
            }
            trace = {"steps": [], "final_answer": {"top_3_predictions": [candidate]}}
            call = subprocess.run(
                [sys.executable, "-I", "scripts/score_replay.py"],
                input=json.dumps({"id": case, "trace": trace}).encode(),
                capture_output=True,
                check=True,
                timeout=20,
                env={
                    k: os.environ[k]
                    for k in ("SystemRoot", "WINDIR", "TMPDIR", "TEMP", "TMP")
                    if k in os.environ
                },
            )
            scores = json.loads(call.stdout)
            if (scores["CA"], scores["FA"]) != expected or scores["JRA"] != int(
                all(expected)
            ):
                raise ValueError("outcome mismatch")
            if scores["ECR"] != 0:
                raise ValueError("empty trace received evidence credit")
        print(case, "four scorer controls passed")


if __name__ == "__main__":
    main()
