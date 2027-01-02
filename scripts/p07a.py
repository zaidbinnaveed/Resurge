"""Sealed development replay and isolated aggregate scoring. Run with PYTHONPATH=src."""

import contextlib
import csv
import hashlib
import importlib
import io
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from uuid import uuid4

if __package__:
    from .p07a_policy import discover, investigate
else:
    from p07a_policy import discover, investigate

ROOT = Path("artifacts/cloud")
PINS = Path("research/manifests")


def verify(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("integrity")
    return data


def setup(root):
    for key, pin in json.loads((PINS / "react.json").read_bytes()).items():
        target = root / key
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(verify(ROOT / "react" / key, pin))
    sys.path.insert(0, str(root))
    return tuple(
        importlib.import_module(m)
        for m in ("runtime.core", "tools.cloudops", "runtime.contracts")
    )


def inputs():
    rows = json.loads(
        verify(
            PINS / "development.json",
            "9ed9438b36d22b8ae2509072cea7c11cf8ae2288bc0240bed8ae68947ed9ce2a",
        )
    )["development"]
    pins = verify(
        PINS / "p07a-observations.csv",
        "0d616e301392b637a65d23bfe7b7745557c39722ea755cdfcda274b317c2059e",
    )
    hashes = {
        row["case"]: row["sha256"] for row in csv.DictReader(pins.decode().splitlines())
    }
    for row in rows:
        case = row["id"]
        yield (
            case,
            {"boutique": "boutique", "trainticket": "train-ticket"}[row["system"]],
            verify(ROOT / "observations" / case / "tool_cache.json", hashes[case]),
        )


class Reader:
    def __init__(self, executor, mode=""):
        self.executor = executor
        self.missing = {
            "no-alerts": "GetAlerts",
            "no-logs": "GetErrorLogs",
            "no-detail": "DescribeResource",
            "no-config": "GetAppYAML",
        }.get(mode)
        self.steps = []
        self.seen = set()

    def __call__(self, tool, **kwargs):
        key = (tool, tuple(sorted(kwargs.items())))
        if len(self.steps) >= 19 or key in self.seen:
            raise ValueError("duplicate or budget")
        self.seen.add(key)
        with contextlib.redirect_stdout(io.StringIO()):
            result = self.executor.execute(tool, kwargs)
        value = "" if tool == self.missing else result["observation"] or ""
        self.steps.append(
            {
                "action_type": "tool",
                "action_name": tool,
                "action_input": kwargs,
                "observation": value,
            }
        )
        return value


def score(row):
    env = {
        k: os.environ[k]
        for k in ("SystemRoot", "TMP", "TEMP", "WINDIR")
        if k in os.environ
    }
    result = subprocess.run(
        [sys.executable, "-I", "scripts/score_replay.py", "--p07a"],
        input=json.dumps(row).encode(),
        env=env,
        stdout=subprocess.PIPE,
        check=True,
        timeout=30,
    )
    return json.loads(result.stdout)


def run(modes):
    output = Path("artifacts") / f"p07a-{uuid4().hex}.jsonl"
    print(output, flush=True)
    with (
        tempfile.TemporaryDirectory() as tmp,
        output.open("x", encoding="utf8") as stream,
    ):
        root = Path(tmp)
        core, tools, contracts = setup(root)
        folder = root / "input"
        folder.mkdir()
        for case, ns, data in inputs():
            (folder / "tool_cache.json").write_bytes(data)
            registry = tools.build_tool_registry(
                tools.create_k8s_tools(str(folder), system=ns)
            )
            for mode in modes:
                start = time.perf_counter()
                read = Reader(core.ToolExecutor(registry), mode.removeprefix("gate-"))
                allowed = contracts.SYSTEM_VALID_SERVICES[ns]
                if mode in ("legacy", "format", "typed"):
                    candidates = discover(read, ns, allowed, mode)
                    supported = False
                else:
                    candidates, supported = investigate(
                        read, ns, allowed, mode.removeprefix("gate-")
                    )
                submit = candidates and (not mode.startswith("gate-") or supported)
                answer = (
                    {
                        "top_3_predictions": [
                            dict(c, rank=i + 1) for i, c in enumerate(candidates[:3])
                        ]
                    }
                    if submit
                    else None
                )
                trace = {"steps": read.steps, "final_answer": answer}
                row = {
                    "id": case,
                    "mode": mode,
                    "trace": trace,
                    "candidates": candidates[:5],
                    "seconds": time.perf_counter() - start,
                    "supported": supported,
                }
                print(json.dumps(row), file=stream, flush=True)
    return output


def summarize(path):
    groups = {}
    with path.with_suffix(".metrics").open("x") as stream:
        for line in path.open(encoding="utf8"):
            row = json.loads(line)
            metrics = score(row)
            metrics.update(
                answer=int(bool(row["trace"].get("final_answer"))),
                seconds=row["seconds"],
                supported=int(row["supported"]),
            )
            groups.setdefault(row["mode"], []).append(metrics)
            print(
                json.dumps({"id": row["id"], "mode": row["mode"], "metrics": metrics}),
                file=stream,
                flush=True,
            )
    for mode, items in groups.items():
        print(
            mode,
            {
                k: round(sum(m[k] for m in items), 4)
                for k in items[0]
                if k
                in (
                    "CA",
                    "FA",
                    "JRA",
                    "ECR",
                    "CA@3",
                    "CA@5",
                    "JRA@3",
                    "JRA@5",
                    "answer",
                    "seconds",
                    "steps",
                )
            },
        )


if __name__ == "__main__":
    summarize(run(sys.argv[1:] or ["legacy", "format", "typed"]))
