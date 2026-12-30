"""Sealed evaluation. No fitting or external tools."""

import base64
import csv
import gzip
import hashlib
import json
import sys
import time
import zlib
from pathlib import Path

import numpy as np
from evid01_lab import ROOT, plan
from evid01_policy import GROUPS, State, record, resolve
from learn06 import TARGETS, observe
from scipy.special import softmax

OUT = Path("artifacts")
HISTORY = ("direct", "weak-rule", "rule", "frozen")
MODES = (
    "adaptive-direct",
    "enhanced",
    "stat",
    "graph",
    "functional",
    "bedi",
    "no-live",
    "no-function",
    "no-mechanism",
    "no-conflict",
    "no-time",
    "no-graph",
    "fixed",
    "forced",
)
FROZEN = json.loads(Path("research/learn-06/weights.json").read_bytes())["target96"]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def dump(file, value):
    file.write_bytes(
        (
            json.dumps(
                value,
                allow_nan=False,
                default=lambda x: x.tolist(),
                sort_keys=True,
                indent=2,
            )
            + "\n"
        ).encode()
    )


def archive():
    data = []
    hosts = []
    for job in range(6):
        lines = Path(f"artifacts/evid{job}.txt").read_text().splitlines()
        assert lines[0].startswith("ENV01 ") and lines[-1].startswith("END01 ")
        host = json.loads(lines[0][6:])
        assert host[0] == job and host[2] == "x86_64"
        hosts.append([host, json.loads(lines[-1][6:])])
        for row, line in zip(plan(job), lines[1:-1], strict=True):
            prefix, digest, blob = line.split()
            raw = zlib.decompress(base64.b64decode(blob, validate=True))
            assert prefix == "OBS01" and sha(raw) == digest
            nonce, *pair = json.loads(raw)
            assert nonce == row["nonce"] and len(pair) == 2
            data.append({"id": nonce, "digest": digest, "pair": pair})
    assert len({x["id"] for x in data}) == len(data)
    dump(ROOT / "observations.json", data)
    dump(ROOT / "hosts.json", hosts)
    dump(
        ROOT / "integrity.json",
        {
            p.name: sha(p.read_bytes().replace(b"\r\n", b"\n"))
            for p in [
                ROOT / (k + ".json") for k in ("manifest", "observations", "hosts")
            ]
        },
    )


def historical(pair, mask):
    # Caller withholds masked channels. The legacy adapter needs 15 slots.
    # Historical input validation requires finite slots even for dropped groups
    # and unused CPU/storage timing fields. Zero padding is never interpreted.
    clean = [
        [t, *[[0 if v is None else v for v in w] for w in (b, a)], listener]
        for t, b, a, listener in pair
    ]
    q, rows, healthy, reads, _ = observe(clean, mask, False)
    q["frozen"] = q["rule"]
    if mask:
        x = np.array(rows)
        z = np.concatenate(
            [np.where(np.isnan(x), FROZEN["median"], x), np.isnan(x)], axis=1
        )
        z = ((z - FROZEN["mean"]) / FROZEN["sd"]).clip(-5, 5)
        p = softmax(z @ np.array(FROZEN["coef"]).T + FROZEN["intercept"], axis=1)
        a = np.r_[p[0, :5] * p[1, 5], p[1, :5] * p[0, 5], p[0, 5] * p[1, 5] * healthy]
        for i in range(2):
            if not (x[i, 7] > 0 or x[i, 9] > 0):
                a[5 * i + 4] = 0
        q["frozen"] = a / a.sum()
    result = {}
    for name, scores in q.items():
        j = int(scores.argmax())
        result[name] = {
            "state": State.HEALTHY if j == 10 else State.FAULTY,
            "answer": None if j == 10 else (j // 5, TARGETS[j % 5]),
            "scores": scores,
            "checks": reads if name in ("rule", "frozen") else [],
        }
    return result


def views(pair):
    # No seed, intervention, case, post-window result or label enters a reader.
    result = {}
    for group, keys in GROUPS.items():
        result[group] = json.dumps(
            [
                [i, k, d["values"][k], d["times"][k]]
                for i, d in enumerate(pair)
                for k in keys
            ]
        ).encode()
    return result


def adjudicate(pair, answer):
    # Separate observable witness checklist, without evaluator labels.
    if answer is None:
        return False
    i, k = answer
    a = pair[i]["values"]
    return {
        "quota": bool(a["reject"] and a["correct"] == 0),
        "delay": a["peer"] == 1 and a["wait"] > 40 and (a["speed"] or 0) > 60,
        "refused": a["listen"] == 0 and a["peer"] == 0 and a["correct"] == 0,
        "exit": a["live"] == 0 and a["ready"] == 0 and a["correct"] == 0,
    }.get(k, False)


def classify(r, d, out):
    truth = r["truth"]
    h = truth == "healthy"
    answer = out["answer"]
    state = out["state"]
    predicted = state == State.HEALTHY
    component = bool(answer and answer[0] == r["target"]) and not h
    mechanism = bool(answer and answer[1] == truth)
    joint = (h and predicted) or (component and mechanism)
    raw = out.get("ranking", [])
    raw_hit = joint if not raw else raw[0][1:3] == (r["target"], truth)
    submitted = predicted or bool(answer)
    conflict = r["case"] in ("false-warning", "cached-ok", "mixed")
    return {
        "all": 1,
        "joint": joint,
        "raw": raw_hit,
        "component": component,
        "mechanism": mechanism,
        "healthy": h,
        "faulty": not h,
        "falseHealthy": not h and predicted,
        "falseAlarm": h and state == State.FAULTY,
        "healthyHit": h and predicted,
        "unknown": state == State.UNKNOWN,
        "faultHit": not h and state == State.FAULTY,
        "submitted": submitted,
        "incorrect": submitted and not joint,
        "diagnosed": bool(answer),
        "supported": joint and adjudicate(d["pair"], answer),
        "conflict": conflict,
        "resolved": conflict and joint,
        "calls": len(out.get("calls", [])),
        "unresolved": state == State.FAULTY and answer is None,
    }


def summarize(rows, outputs, flags):
    def counts(indices):
        return {k: sum(int(flags[i][k]) for i in indices) for k in flags[0]}

    result = {
        "overall": counts(range(len(rows))),
        "common": counts(
            [
                i
                for i, r in enumerate(rows)
                if r["truth"] not in ("exit", "other") and r["case"] != "quiet"
            ]
        ),
    }
    for key in ("case", "app", "job", "truth"):
        result[key] = {
            str(v): counts([i for i, r in enumerate(rows) if r[key] == v])
            for v in sorted({r[key] for r in rows})
        }
    for kind in ("state", "joint"):
        labels = (
            list(State)
            if kind == "state"
            else ["healthy", "unknown", "unresolved"]
            + [f"{i}.{c}" for i in range(2) for c in (*TARGETS, "exit", "other")]
        )
        table = np.zeros((len(labels), len(labels)), int)
        for r, out in zip(rows, outputs, strict=True):
            a = out["answer"]
            if kind == "state":
                y = State.HEALTHY if r["truth"] == "healthy" else State.FAULTY
                pred = out["state"]
            else:
                y = (
                    "healthy"
                    if r["truth"] == "healthy"
                    else f"{r['target']}.{r['truth']}"
                )
                pred = (
                    f"{a[0]}.{a[1]}"
                    if a
                    else "unresolved"
                    if out["state"] == State.FAULTY
                    else out["state"].lower()
                )
            table[labels.index(y), labels.index(pred)] += 1
        result[kind + "Matrix"] = [labels, table]
    accepted = [
        (
            int(f["submitted"]),
            int(bool(o.get("ranking")) and o["ranking"][0][0] >= 2),
            int(f["joint"]),
        )
        for o, f in zip(outputs, flags, strict=True)
        if f["submitted"]
    ]
    risk = {}
    for k in (66, 99, 119):
        left = k
        hits = 0
        for tier in (1, 0):
            subset = [h for _, t, h in accepted if t == tier]
            if subset:
                hits += min(left, len(subset)) * sum(subset) / len(subset)
                left = max(0, left - len(subset))
        risk[k] = None if left else 1 - hits / k
    result["risk"] = risk
    return result


def run():
    for name, digest in json.loads((ROOT / "integrity.json").read_bytes()).items():
        assert sha((ROOT / name).read_bytes().replace(b"\r\n", b"\n")) == digest
    rows = json.loads((ROOT / "manifest.json").read_bytes())
    assert rows == [r for j in range(6) for r in plan(j)]
    data = json.loads((ROOT / "observations.json").read_bytes())
    results = {m: [] for m in (*HISTORY, *MODES)}
    timing = {m: [] for m in MODES}
    follow = {}
    for index, (r, d) in enumerate(zip(rows, data, strict=True)):
        assert r["nonce"] == d["id"]
        pair = d["pair"]
        store = views(pair)
        now = max(x["end"] for x in pair)
        mask = r["mask"]
        legacy = []
        for x in pair:
            _, b, a, listener = x["pair"]
            b, a = b.copy(), a.copy()
            if mask:
                sl = slice(5, 9) if mask == "file" else slice(9, 15)
                b[sl] = a[sl] = [None] * len(b[sl])
            legacy.append([0, b, a, listener])
        if any(x["values"]["client"] is None for x in pair):
            old = {m: {"state": State.UNKNOWN, "answer": None} for m in HISTORY}
        else:
            old = historical(legacy, mask)
        for m, o in old.items():
            results[m].append(o)

        def read(group, store=store):
            buf = store[group]
            ref = sha(buf)
            return [record(*args, ref) for args in json.loads(buf)]

        for m in MODES[index % len(MODES) :] + MODES[: index % len(MODES)]:
            tick = time.perf_counter_ns()
            out = resolve(read, now, m)
            timing[m].append(time.perf_counter_ns() - tick)
            out["bytes"] = sum(len(store[g]) for g in out["calls"])
            results[m].append(out)
        for x in pair:
            if x["follow"]:
                follow.setdefault(r["case"], []).append(
                    all(
                        t > x["end"] and latency <= 60 and ok
                        for t, latency, ok in x["follow"]
                    )
                )
    metrics = {}
    with (OUT / "ablations.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        for m, outs in results.items():
            flags = [
                classify(r, d, o) for r, d, o in zip(rows, data, outs, strict=True)
            ]
            metrics[m] = summarize(rows, outs, flags)
            if m == HISTORY[0]:
                writer.writerow(["method", *metrics[m]["overall"]])
            writer.writerow([m, *metrics[m]["overall"].values()])
    comparison = {}
    for field in ("joint", "calls", "falseAlarm", "falseHealthy"):
        diff = [
            metrics["bedi"]["job"][str(j)][field]
            - metrics["enhanced"]["job"][str(j)][field]
            for j in range(6)
        ]
        comparison[field] = [diff, min(diff), max(diff)]
    dump(
        OUT / "metrics.json",
        {"arms": metrics, "paired": comparison, "recovery": follow},
    )
    dump(
        OUT / "cost.json",
        {
            k: {
                "nanoseconds": v,
                "median_us": np.median(v) / 1000,
                "p95_us": np.percentile(v, 95) / 1000,
                "bytes": sum(o["bytes"] for o in results[k]),
            }
            for k, v in timing.items()
        },
    )
    (OUT / "traces.json.gz").write_bytes(
        gzip.compress(
            json.dumps(results, default=lambda a: a.tolist(), allow_nan=False).encode(),
            mtime=0,
        )
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["archive"]:
        archive()
    elif sys.argv[1:] == ["plan"]:
        dump(ROOT / "manifest.json", [r for j in range(6) for r in plan(j)])
    elif not sys.argv[1:]:
        run()
    else:
        raise ValueError("unknown mode")
