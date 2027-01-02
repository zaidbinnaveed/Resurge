"""Paired offline assistance and upstream ReAct, with identical greedy completion limits."""

import importlib
import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from threading import Event, Thread
from uuid import uuid4

from p07a import Reader, inputs, setup, summarize
from p07a_policy import investigate
from react_smoke import LocalRunner
from replay_smoke import sample

from resurge.replay import ReplayError


class Greedy(LocalRunner):
    max_calls = 20

    def __init__(self, root):
        super().__init__(root)
        self.memo = {}

    def generate(self, prompt):
        if prompt in self.memo and len(self.calls) < self.max_calls:
            value = self.memo[prompt]
            self.calls.append(
                {k: v for k, v in value.items() if k != "text"} | {"cached": True}
            )
            return value
        stop = Event()
        usage = {"peak_rss": 0, "cpu_seconds": 0, "min_available": 2**50}
        sampler = Thread(target=sample, args=(stop, usage))
        sampler.start()
        try:
            value = super().generate(prompt)
            self.memo[prompt] = value
            return value
        except Exception as exc:
            self.calls[-1]["failure"] = type(exc).__name__
            raise
        finally:
            stop.set()
            sampler.join()
            self.calls[-1].update(usage)
            print(
                len(self.calls),
                self.calls[-1].get("input_tokens"),
                self.calls[-1].get("failure", "ok"),
                flush=True,
            )


def assist(runner, read, ns, allowed, policy):
    candidates, supported = investigate(read, ns, allowed, policy)
    status = "deterministic"
    if not supported and len(candidates) > 1:
        evidence = sorted(
            set(
                re.findall(
                    r"\b(?:LATENCY_DEGRADATION|RESOURCE_SATURATION|TRAFFIC_ANOMALY|THROUGHPUT_DROP|NETWORK_QUALITY_DEGRADED|HTTPError|[45]0[034])\b",
                    str(read.steps),
                )
            )
        )
        prompt = (
            "Select the most plausible Kubernetes diagnosis. Return just the zero-based index. Signals: "
            + json.dumps(evidence)
            + " Choices: "
            + json.dumps(list(enumerate(candidates[:5])))
        )
        try:
            response = runner.generate(prompt)["text"].strip()
            status = "invalid"
            if re.fullmatch("[0-4]", response) and int(response) < len(candidates):
                candidates.insert(0, candidates.pop(int(response)))
                status = "selected"
        except (ReplayError, subprocess.SubprocessError, OSError, ValueError):
            status = "failed"
    answer = (
        {
            "top_3_predictions": [
                dict(c, rank=i + 1) for i, c in enumerate(candidates[:3])
            ]
        }
        if candidates
        else None
    )
    return (
        {"steps": read.steps, "final_answer": answer},
        candidates[:5],
        supported,
        status,
    )


def run(modes):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        core, tools, contracts = setup(root)
        context = importlib.import_module("harness.context")
        harness = importlib.import_module("harness.harness")
        runner = Greedy(root)
        folder = root / "input"
        folder.mkdir()
        for mode in modes:
            output = Path("artifacts") / f"p07a-{mode}-{uuid4().hex}.jsonl"
            print(output, flush=True)
            with output.open("x", encoding="utf8") as stream:
                for case, ns, data in inputs():
                    (folder / "tool_cache.json").write_bytes(data)
                    registry = tools.build_tool_registry(
                        tools.create_k8s_tools(str(folder), system=ns)
                    )
                    executor = core.ToolExecutor(registry)
                    runner.calls = []
                    start = time.perf_counter()
                    if mode in ("assist", "hybrid-assist"):
                        trace, candidates, supported, status = assist(
                            runner,
                            Reader(executor),
                            ns,
                            contracts.SYSTEM_VALID_SERVICES[ns],
                            "hybrid" if mode == "hybrid-assist" else "fixed",
                        )
                    else:
                        state = core.init_case_state(
                            case_id="incident",
                            system_name=ns,
                            question=f"Diagnose the root cause of the Kubernetes incident in namespace {ns}.",
                            max_steps=20,
                        )
                        final = harness.CloudOpsHarness(
                            context_builder=context.ContextBuilder(
                                tools_description=tools.render_tools_description(
                                    registry
                                ),
                                expected_output=contracts.build_expected_output(ns),
                            ),
                            model_runner=runner,
                            output_parser=core.OutputParser(),
                            tool_executor=executor,
                            trace_logger=core.TraceLogger(root / "trace"),
                        ).run_case(state)
                        trace = final.to_dict()
                        candidates = []
                        supported = False
                        status = final.stop_reason
                    row = {
                        "id": case,
                        "mode": mode,
                        "trace": trace,
                        "candidates": candidates,
                        "seconds": time.perf_counter() - start,
                        "supported": supported,
                        "calls": runner.calls,
                        "status": status,
                    }
                    print(json.dumps(row), file=stream, flush=True)
                    print(case, status, round(row["seconds"], 2), flush=True)
            summarize(output)


if __name__ == "__main__":
    run(
        ("hybrid-assist",)
        if sys.argv[1:] == ["--hybrid-assist"]
        else ("assist", "react")
    )
