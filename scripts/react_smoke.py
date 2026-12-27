"""Two-step development smoke of the pinned skill-free harness. No network client."""

import importlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from uuid import uuid4

import psutil
from replay_smoke import score

from resurge.replay import (
    BINARY,
    CACHE,
    MODEL,
    NS,
    ReplayError,
    completion_payload,
    digest,
)

TOKENIZER = "4d8e648e98dd17b6db74534026830a3a522d98902e6952e6e9bd7c98cc3a1fa6"


class LocalRunner:
    max_calls = 2

    def __init__(self, root):
        self.root = root
        self.model = Path(os.getenv("RESURGE_MODEL", "artifacts/qwen.gguf")).resolve()
        self.binary = Path(
            os.getenv("RESURGE_BINARY", "artifacts/llama/llama-completion.exe")
        ).resolve()
        self.tokenizer = self.binary.with_name("llama-tokenize.exe")
        for file, expected in [
            (self.tokenizer, TOKENIZER),
            (self.binary, BINARY),
            (self.model, MODEL),
        ]:
            if digest(file) != expected:
                raise ReplayError("integrity")
        self.calls = []

    def invoke(self, exe, args):
        result = subprocess.run(
            [str(exe), "-m", str(self.model), "--offline", "-f", "prompt.txt", *args],
            env={
                k: os.environ[k]
                for k in ("SystemRoot", "WINDIR", "TMP", "TEMP")
                if k in os.environ
            },
            cwd=self.root,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            check=True,
            timeout=150,
        )
        return result

    def generate(self, prompt):
        trace = {}
        self.calls.append(trace)
        if (
            len(self.calls) > self.max_calls
            or len(prompt) > 30000
            or re.search(
                r"(?i)(?:<\||bearer\s+|-----BEGIN |password\s*[:=]|api[_-]?key\s*[:=]|milestone\.json|process-label/)",
                prompt,
            )
        ):
            raise ReplayError("unsafe_context")
        framed = f"<|im_start|>user\n{prompt}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"
        (self.root / "prompt.txt").write_bytes(framed.encode())
        trace["prompt_hash"] = digest(self.root / "prompt.txt")
        ids = json.loads(self.invoke(self.tokenizer, ["--ids"]).stdout)
        trace["input_tokens"] = len(ids)
        if (
            len(ids) > 6144 - 192
            or psutil.virtual_memory().available < 1400 * 1024 * 1024
        ):
            raise ReplayError("budget")
        start = time.monotonic()
        result = self.invoke(
            self.binary,
            [
                "--no-conversation",
                "--no-display-prompt",
                "--no-warmup",
                "--color",
                "off",
                "-c",
                "6144",
                "-t",
                "2",
                "-ngl",
                "0",
                "-n",
                "192",
                "--temp",
                "0",
                "--seed",
                "17",
            ],
        )
        elapsed = time.monotonic() - start
        counts = re.findall(
            rb"eval time\s*=.*?/\s*(\d+)\s+(?:tokens|runs)", result.stderr
        )
        if len(counts) != 2:
            raise ReplayError("accounting")
        trace.update({"latency": elapsed, "output_tokens": int(counts[1]) + 1})
        return {**trace, "text": completion_payload(result.stdout).decode()}


def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for key, expected in json.loads(
            Path("research/manifests/react.json").read_bytes()
        ).items():
            source = Path("artifacts/cloud/react") / key
            dest = root / key
            dest.parent.mkdir(exist_ok=True)
            dest.write_bytes(source.read_bytes())
            if digest(dest) != expected:
                raise ReplayError("harness_integrity")
        sys.path.insert(0, str(root))
        core = importlib.import_module("runtime.core")
        tools = importlib.import_module("tools.cloudops")
        harness = importlib.import_module("harness.harness")
        context = importlib.import_module("harness.context")
        contracts = importlib.import_module("runtime.contracts")
        runner = LocalRunner(root)
        output = Path("artifacts") / f"react-{uuid4().hex}.jsonl"
        print(output, flush=True)
        failures = 0
        for case, namespace in NS.items():
            runner.calls = []
            folder = root / "input"
            folder.mkdir(exist_ok=True)
            cache = folder / "tool_cache.json"
            cache.write_bytes(
                (Path("artifacts/cloud/observations") / case / cache.name).read_bytes()
            )
            if digest(cache) != CACHE[case]:
                raise ReplayError("snapshot_integrity")
            registry = tools.build_tool_registry(
                tools.create_k8s_tools(str(folder), system=namespace)
            )
            builder = context.ContextBuilder(
                tools_description=tools.render_tools_description(registry),
                expected_output=contracts.build_expected_output(namespace),
            )
            state = core.init_case_state(
                case_id="incident",
                system_name=namespace,
                question=f"The Kubernetes environment in namespace `{namespace}` is experiencing a fault. A high-level symptom has been reported: 'Partial Service Unreachability.'. Diagnose the root cause of this incident.",
                max_steps=2,
            )
            final = harness.CloudOpsHarness(
                context_builder=builder,
                model_runner=runner,
                output_parser=core.OutputParser(),
                tool_executor=core.ToolExecutor(registry),
                trace_logger=core.TraceLogger(root / "trace"),
            ).run_case(state)
            trace = final.to_dict()
            summary = {
                "case": case,
                "calls": runner.calls,
                "reason": final.stop_reason,
                "metrics": score(case, trace),
                "actions": [s.action_type for s in final.history],
            }
            if any("output_tokens" not in c for c in runner.calls):
                failures += 1
                summary["incomplete"] = True
            print(json.dumps(summary), flush=True)
            with output.open("a", encoding="utf8") as stream:
                print(json.dumps(summary), file=stream)
        if failures:
            raise ReplayError("incomplete baseline")


if __name__ == "__main__":
    main()
