"""Replay only the sealed local hybrid trajectories, with no evaluator or model."""

import json
import sys
from pathlib import Path

from p07a import Reader, verify
from p07a_policy import investigate
from p07a_replicas import ReplicaView


class Transcript:
    def __init__(self, steps):
        self.steps = steps
        self.index = 0

    def execute(self, tool, args):
        step = self.steps[self.index]
        if (step["action_name"], step["action_input"]) != (tool, args):
            raise ValueError("action drift")
        self.index += 1
        return {"observation": step["observation"]}


def main():
    data = verify(
        Path(sys.argv[1]),
        "36b7f751c3740eb046438e2978efe1a7601c00a8162f0ca83b3a4be041b4a455",
    )
    contracts = verify(
        Path("artifacts/cloud/react/runtime/contracts.py"),
        json.loads(Path("research/manifests/react.json").read_bytes())[
            "runtime/contracts.py"
        ],
    )
    import ast

    allowed = next(
        ast.literal_eval(node.value)
        for node in ast.parse(contracts).body
        if isinstance(node, ast.Assign)
        and isinstance(node.targets[0], ast.Name)
        and node.targets[0].id == "SYSTEM_VALID_SERVICES"
    )
    seen = set()
    for row in map(json.loads, data.splitlines()):
        if row["mode"] != "hybrid":
            continue
        steps = row["trace"]["steps"]
        ns = steps[0]["action_input"]["namespace"]
        for mode in ("hybrid", "containers"):
            feed = Transcript(steps)
            predictions, gate = investigate(
                ReplicaView(Reader(feed)), ns, allowed[ns], mode
            )
            if (
                feed.index != len(steps)
                or predictions[:5] != row["candidates"]
                or gate != row["supported"]
            ):
                raise ValueError("decision drift")
        seen.add(row["id"])
    if seen != {f"d{i:02}" for i in range(24)}:
        raise ValueError("split drift")
    print("24 sealed transcripts matched for each adapter")


if __name__ == "__main__":
    main()
