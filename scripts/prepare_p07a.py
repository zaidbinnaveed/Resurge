"""Rehydrate pinned development observations or evaluator inputs separately."""

import argparse
import csv
import io
import json
from pathlib import Path

from p07a import PINS, ROOT, verify
from prepare_replay import BASE, fetch


def prepare(labels=False):
    data = verify(
        PINS / "development.json",
        "9ed9438b36d22b8ae2509072cea7c11cf8ae2288bc0240bed8ae68947ed9ce2a",
    )
    manifest = json.loads(data)
    if not BASE.endswith(manifest["pin"]):
        raise ValueError("upstream revision")
    if labels:
        pins = json.loads(
            verify(
                PINS / "p07a-evaluator.json",
                "656164ddb869cf5238ac7632a6bedd1a811da48a7572d1a73ff82a207a23250c",
            )
        )
        folder, directory, name = "labels", "process-label", "milestone.json"
        for key, digest in manifest["hashes"].items():
            if key.endswith(".py"):
                target = ROOT / "scorer" / key
                fetch(f"{BASE}/agents/cloudops_agent/{key}", target)
                verify(target, digest)
    else:
        raw = verify(
            PINS / "p07a-observations.csv",
            "0d616e301392b637a65d23bfe7b7745557c39722ea755cdfcda274b317c2059e",
        )
        pins = {
            r["case"]: r["sha256"] for r in csv.DictReader(io.StringIO(raw.decode()))
        }
        folder, directory, name = "observations", "benchmark", "tool_cache.json"
        for key, digest in json.loads(
            Path("research/manifests/react.json").read_bytes()
        ).items():
            target = ROOT / "react" / key
            fetch(f"{BASE}/agents/cloudops_agent/{key}", target)
            verify(target, digest)
    for row in manifest["development"]:
        path = "/".join(row[k] for k in ("system", "category", "name"))
        target = ROOT / folder / row["id"] / name
        fetch(f"{BASE}/{directory}/{path}/{name}", target)
        verify(target, pins[row["id"]])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--evaluator", action="store_true")
    prepare(parser.parse_args().evaluator)
