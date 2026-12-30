"""Matched local workloads. Emit numeric telemetry only."""

import json
import platform
import random
import tempfile
import time
from pathlib import Path

from learn06_probe import trial


def plan():
    rng = random.Random(706)
    for block, style in enumerate(
        ["serial", "overlap", "transaction", "wal", "compressed", "wal"]
    ):
        split = ["train", "train", "cal", "test", "test", "test"][block]
        cells = [
            (f, c)
            for f in ("sync", "quota", "delay", "reset", "refused", "healthy")
            for c in ("clean", "file", "tcp", "overlap")
        ]
        rng.shuffle(cells)
        for j, (fault, condition) in enumerate(cells):
            yield {
                "seed": 706000 + block * 1000 + j * 10,
                "style": style,
                "split": split,
                "fault": fault,
                "condition": condition,
                "target": rng.randrange(2),
                "weak": rng.random() < 0.35,
                "load": rng.choice([0.4, 0.8, 1.3]),
                "decoy": rng.randrange(2),
            }


if __name__ == "__main__":
    assert platform.machine().lower() in ("amd64", "x86_64")
    start = time.monotonic()
    print(
        "L06",
        json.dumps(
            [
                platform.system(),
                platform.machine(),
                platform.python_version(),
                platform.release(),
            ]
        ),
        flush=True,
    )
    for r in plan():
        assert time.monotonic() - start < 600
        pair = []
        with tempfile.TemporaryDirectory() as tmp:
            for i in range(2):
                path = Path(tmp) / str(i)
                path.touch()
                target = i == r["target"]
                pair.append(
                    trial(
                        [
                            r["seed"] + i,
                            r["fault"] if target else "",
                            r["weak"],
                            r["load"],
                            r["style"],
                            i == r["decoy"],
                            not target and r["condition"] == "overlap",
                        ],
                        str(path),
                    )
                )
        print("L06", json.dumps([r["seed"], *pair]), flush=True)
    print("L06", json.dumps([time.monotonic() - start, time.process_time()]))
