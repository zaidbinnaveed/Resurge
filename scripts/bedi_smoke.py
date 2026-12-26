"""Paired CPU development runs. Score only after all decisions are sealed."""

import json
import time
from hashlib import sha256
from pathlib import Path
from threading import Event, Thread
from uuid import uuid4

from replay_smoke import sample, score

from resurge.bedi import RELIABILITY, signature, simulate, verify, verify_v1
from resurge.bedi_replay import collect
from resurge.replay import NS, Prediction, ReplayError, Snapshot, infer

ROOT = Path("artifacts/cloud/observations")


def run(case, arm):
    snapshot = Snapshot(case, ROOT)
    start = time.monotonic()
    stop = Event()
    usage = {"peak_rss": 0, "min_available": 2**60, "cpu_seconds": 0}
    watcher = Thread(target=sample, args=(stop, usage))
    watcher.start()
    outputs = {arm: None}
    audit = {}
    try:
        if arm == "fixed":
            prompt = snapshot.prompt()
        else:
            graph, node, prompt = collect(snapshot, start + 5)
            refs = tuple(f.id for f in graph.facts if f.node == node)
            audit.update(
                nodes=len(graph.nodes),
                edges=len(graph.edges),
                refs=refs,
                rank=graph.rank(),
                signals=[f.signal for f in graph.facts],
            )
            outputs["rule"] = Prediction(
                fault_object=node, root_cause=graph.facts[0].signal
            )
            outputs["graph"] = Prediction(
                fault_object=graph.rank()[0], root_cause=graph.facts[0].signal
            )
            outputs["signature"] = Prediction(
                fault_object=node, root_cause=signature(list(graph.facts))
            )
            outputs["bedi"] = None
            outputs["exploratory_v2"] = None
        audit["prompt"] = sha256(prompt.encode()).hexdigest()
        result = infer(
            Path("artifacts/llama/llama-completion.exe"),
            Path("artifacts/qwen.gguf"),
            prompt,
        )
        usage.update(
            seconds=result.seconds,
            tokens=[result.prompt_tokens, result.generated_tokens],
        )
        outputs[arm] = result.prediction
        if arm != "fixed":
            decision = verify_v1(graph, node, refs, result.prediction)
            strict = verify(graph, node, refs, result.prediction)
            outputs["exploratory_v2"] = strict.prediction
            audit["strict_reason"] = strict.reason
            outputs["bedi"] = decision.prediction
            audit.update(reason=decision.reason, confidence=decision.confidence)
    except (ReplayError, ValueError) as exc:
        audit["error"] = str(exc) if isinstance(exc, ReplayError) else "validation"
        if arm != "fixed":
            for key in ("rule", "graph", "signature", "bedi", "exploratory_v2"):
                outputs.setdefault(key, None)
    finally:
        stop.set()
        watcher.join()
    usage["elapsed"] = time.monotonic() - start
    steps = [obs.step() for obs in snapshot.steps]
    audit.update(
        usage=usage,
        cost=sum(1 if o.query.tool == "GetResources" else 2 for o in snapshot.steps),
        calls=[o.query.model_dump() for o in snapshot.steps],
    )
    return audit, {k: v.model_dump() if v else None for k, v in outputs.items()}, steps


def main():
    path = Path("artifacts") / f"bedi-{uuid4().hex}.jsonl"
    print(path, flush=True)
    sealed = []
    validation = simulate(502, 2000)
    print(
        "validation",
        len(validation),
        RELIABILITY,
        sum((RELIABILITY[k] - ok) ** 2 for k, ok in validation) / len(validation),
        sum(k == 2 for k, _ in validation),
        flush=True,
    )
    with path.open("x", encoding="utf8") as log:
        for repeat in range(2):
            for case in NS:
                for arm in ("fixed", "ungated"):
                    audit, outputs, steps = run(case, arm)
                    row = {
                        "repeat": repeat,
                        "case": case,
                        "arm": arm,
                        "audit": audit,
                        "outputs": outputs,
                    }
                    print(json.dumps(row), file=log, flush=True)
                    print(
                        case,
                        arm,
                        audit.get("reason"),
                        audit.get("error"),
                        audit["usage"],
                        flush=True,
                    )
                    sealed.append((row, steps))
        for row, steps in sealed:
            results = {}
            for name, pred in row["outputs"].items():
                trace = {
                    "steps": steps,
                    "final_answer": {"top_3_predictions": [pred]} if pred else None,
                }
                results[name] = score(row["case"], trace)
            print(
                json.dumps(
                    {"case": row["case"], "repeat": row["repeat"], "metrics": results}
                ),
                file=log,
                flush=True,
            )
            print(
                row["case"],
                {k: (v["JRA"], v["ECR"]) for k, v in results.items()},
                flush=True,
            )
    if any("error" in row["audit"] for row, _ in sealed):
        raise ReplayError("incomplete")


if __name__ == "__main__":
    main()
