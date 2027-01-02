"""Summarize complete paired trials without publishing observations or model text."""

import csv
import hashlib
import json
import random
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median


def records(paths):
    groups = defaultdict(dict)
    for path in paths:
        with (
            path.open(encoding="utf8") as traces,
            path.with_suffix(".metrics").open() as results,
        ):
            for line, result in zip(traces, results, strict=True):
                row = json.loads(line)
                scored = json.loads(result)
                mode = row["mode"]
                case = row["id"]
                if (
                    scored["id"] != case
                    or scored["mode"] != mode
                    or case in groups[mode]
                ):
                    raise ValueError("unpaired")
                metrics = scored["metrics"]
                steps = row["trace"]["steps"]
                calls = row.get("calls", [])
                if len(steps) > 20 or len(calls) > 20 or metrics["steps"] > 20:
                    raise ValueError("budget exceeded")
                tools = [
                    (s["action_name"], json.dumps(s["action_input"], sort_keys=True))
                    for s in steps
                    if s["action_type"] == "tool"
                ]
                metrics.update(
                    submitted_with_one_read=int(
                        bool(metrics["answer"]) and len(set(tools)) < 2
                    ),
                    unsupported=metrics["answer"] * (1 - metrics["supported"]),
                    answers_without_ECR=metrics["answer"] * (1 - metrics["ECR"]),
                    incorrect=metrics["answer"] - metrics["JRA"],
                    invalid=sum(s["action_type"] == "invalid" for s in steps),
                    duplicates=len(tools) - len(set(tools)),
                    cached=sum(bool(c.get("cached")) for c in calls),
                    invocations=len(calls),
                    failed=sum("failure" in c for c in calls),
                    timeouts=sum(c.get("failure") == "TimeoutExpired" for c in calls),
                    input_tokens=sum(
                        c.get("input_tokens", 0) for c in calls if "output_tokens" in c
                    ),
                    output_tokens=sum(c.get("output_tokens", 0) for c in calls),
                    inference_seconds=sum(c.get("latency", 0) for c in calls),
                    rss=max((c.get("peak_rss", 0) for c in calls), default=0),
                    cpu=sum(c.get("cpu_seconds", 0) for c in calls),
                )
                groups[mode][case] = metrics
    return groups


def interval(groups, baseline):
    """Exploratory paired percentile interval, resampling whole incident categories."""
    clusters = defaultdict(list)
    manifest = json.loads(Path("research/manifests/development.json").read_bytes())
    for row in manifest["development"]:
        clusters[row["category"]].append(row["id"])
    rng = random.Random(1707)
    differences = []
    for _ in range(10000):
        draw = rng.choices(list(clusters.values()), k=len(clusters))
        keys = [key for cluster in draw for key in cluster]
        differences.append(
            sum(
                groups["hybrid"][key]["JRA"] - groups[baseline][key]["JRA"]
                for key in keys
            )
            / len(keys)
        )
    differences.sort()
    return differences[249], differences[9749]


def aggregate(groups):
    baseline = groups["fixed"]
    for mode, rows in groups.items():
        if set(rows) != {f"d{i:02}" for i in range(24)} or set(rows) != set(baseline):
            raise ValueError("incomplete split")
        counts = {
            key: int(sum(r[key] for r in rows.values()))
            for key in (
                "JRA",
                "CA",
                "FA",
                "ECR",
                "answer",
                "incorrect",
                "unsupported",
                "answers_without_ECR",
                "submitted_with_one_read",
                "CA@3",
                "CA@5",
                "JRA@3",
                "JRA@5",
                "steps",
                "duplicates",
                "invalid",
                "invocations",
                "cached",
                "failed",
                "timeouts",
                "input_tokens",
                "output_tokens",
            )
        }
        if mode == "react":
            # One unique read cannot demonstrate independent corroboration.
            if counts["submitted_with_one_read"] != counts["answer"]:
                counts["unsupported"] = None
            else:
                counts["unsupported"] = counts["submitted_with_one_read"]
            for k in ("CA@3", "CA@5", "JRA@3", "JRA@5"):
                counts[k] = None
        yield {
            "mode": mode,
            **counts,
            "JRA_rate": round(counts["JRA"] / 24, 5),
            "coverage": round(counts["answer"] / 24, 5),
            "conditional_accuracy": round(counts["JRA"] / counts["answer"], 5)
            if counts["answer"]
            else None,
            "logical_generation_seconds": round(
                sum(m["inference_seconds"] for m in rows.values()), 3
            ),
            "gained_vs_fixed": sum(
                r["JRA"] > baseline[k]["JRA"] for k, r in rows.items()
            ),
            "lost_vs_fixed": sum(
                r["JRA"] < baseline[k]["JRA"] for k, r in rows.items()
            ),
            "total_seconds": round(sum(r["seconds"] for r in rows.values()), 5),
            "median_ms": round(1000 * median(r["seconds"] for r in rows.values()), 4),
            "sampled_model_peak_bytes": max(r["rss"] for r in rows.values()) or None,
            "sampled_model_cpu_s": round(sum(r["cpu"] for r in rows.values()), 3)
            or None,
        }


if __name__ == "__main__":
    paths = [Path(p) for p in sys.argv[1:]]
    for path in paths:
        print(path.name, hashlib.sha256(path.read_bytes()).hexdigest(), file=sys.stderr)
    groups = records(paths)
    results = list(aggregate(groups))
    for mode in ("fixed", "weighted", "relative", "react"):
        if mode in groups and "hybrid" in groups:
            print("hybrid minus", mode, interval(groups, mode), file=sys.stderr)
    writer = csv.DictWriter(
        sys.stdout, fieldnames=results[0].keys(), lineterminator="\n"
    )
    writer.writeheader()
    writer.writerows(results)
