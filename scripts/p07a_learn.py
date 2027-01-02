"""LEARN-01. Offline RCAEval RE1 metric experiment. No cluster or broker access."""

import csv
import functools
import hashlib
import io
import json
import math
import operator
import random
import time
import zipfile
from pathlib import Path
from statistics import mean, pstdev

import psutil

SOURCES = {
    "OB": "47cce26ed24140e8974e68f9db2a5e9c",
    "SS": "d2b15cbd3bb3cf6ec5f3cc65f7fac225",
}
FAULTS = ("cpu", "mem", "delay", "loss", "disk")
CHANNELS = ("cpu", "mem", "latency", "error", "load")
SPLIT = {
    "adservice": "train",
    "cartservice": "train",
    "checkoutservice": "train",
    "currencyservice": "dev",
    "productcatalogservice": "cal",
}


def digest(x):
    return hashlib.sha256(x).hexdigest()


def extract(raw):
    rows = list(csv.reader(io.StringIO(raw.decode())))
    h = rows.pop(0)
    mid = len(rows) // 2
    # Uniform 10 s grid. No injection file, absolute time, sample count or path as features.
    t = next(
        float(r[i]) for r in rows[mid:] for i, c in enumerate(h) if c == "time" and r[i]
    )
    grid = {}
    for r in rows:
        stamp = next(
            (float(r[i]) for i, c in enumerate(h) if c == "time" and r[i]), None
        )
        if stamp is None:
            continue
        delta = round(stamp - t)
        if -300 <= delta < 300 and delta % 10 == 0:
            grid[delta] = r
    if len(grid) < 48:
        raise ValueError(("sparse", len(grid)))
    data = {}
    for i, name in enumerate(h):
        service, _, channel = name.rpartition("_")
        channel = {
            "container-cpu-usage-seconds-total": "cpu",
            "container-memory-working-set-bytes": "mem",
            "istio-latency-90": "latency",
            "istio-error-total": "error",
            "istio-request-total": "load",
        }.get(channel, channel)
        if channel not in CHANNELS:
            continue
        before, after = [], []
        for d, r in sorted(grid.items()):
            if r[i] and math.isfinite(v := float(r[i])):
                (before if d < 0 else after).append(v)
        if min(len(before), len(after)) < 5:
            continue
        base = mean(before)
        scale = max(pstdev(before), abs(base) * 0.01, 1e-9)
        z = [max(-8, min(8, (x - base) / scale)) / 8 for x in after]
        data.setdefault(service, {})[channel] = (
            mean(z),
            max(z),
            mean(z[:5]),
            min(z),
            1.0,
        )
    return t, data


def candidates(data, drop=None):
    out = {}
    for service, signals in sorted(data.items()):
        values = [
            v
            for c in CHANNELS
            for v in (signals.get(c, (0,) * 5) if c != drop else (0,) * 5)
        ]
        for j, f in enumerate(FAULTS):
            # Shared measurement features plus mechanism interactions.
            out[service, f] = values + functools.reduce(
                operator.iadd,
                ([1] + values if k == j else [0] * 26 for k in range(5)),
                [],
            )
    return out


def load(system, seen, drop=None):
    path = Path(f"artifacts/RE1-{system}.zip")
    with path.open("rb") as file:
        if hashlib.file_digest(file, "md5").hexdigest() != SOURCES[system]:
            raise ValueError("archive mismatch")
        file.seek(0)
        archive = hashlib.file_digest(file, "sha256").hexdigest()
    manifest = []
    cases = []
    with zipfile.ZipFile(path) as z:
        for name in sorted(z.namelist()):
            if not name.endswith("/data.csv"):
                continue
            raw = z.read(name)
            t, data = extract(raw)
            x = candidates(data, drop)
            group = name.split("/")[-3]
            y = tuple(group.rsplit("_", 1))
            split = SPLIT[y[0]] if system == "OB" else "validation"
            key = digest(raw)
            if key in seen or any(
                s == system and abs(t - u) < 600 and p != split
                for s, u, p in seen.values()
            ):
                raise ValueError("duplicate or overlap")
            seen[key] = (system, t, split)
            manifest.append((name, key, t, split))
            cases.append((split, x, y))
    if len(cases) != 125:
        raise ValueError("case count")
    return cases, [archive, digest(json.dumps(manifest).encode())]


def dot(w, x):
    return sum(a * b for a, b in zip(w, x, strict=True))


def sigmoid(x):
    return 1 / (1 + math.exp(-max(-40, min(40, x))))


def order(x, w):
    return sorted(x, key=lambda k: w(x[k]), reverse=True)


def accuracy(cases, w):
    return mean(order(x, w)[0] == y for _, x, y in cases)


def fit(train, dev, pair, rate):
    if any(p != "train" for p, _, _ in train):
        raise ValueError("partition")
    rng = random.Random(707)
    w = [0.0] * 155

    def score(x):
        return dot(w, x)

    curve = []
    start = time.process_time()
    for epoch in range(10):
        for _, x, y in rng.sample(train, len(train)):
            if y not in x:
                continue
            neg = [k for k in x if k != y]
            hard = max(neg, key=lambda k: score(x[k]))
            for k in [hard, rng.choice(neg)]:
                examples = (
                    [([a - b for a, b in zip(x[y], x[k])], 1)]
                    if pair
                    else [(x[y], 1), (x[k], 0)]
                )
                for v, label in examples:
                    step = rate * (label - sigmoid(score(v)))
                    for i, a in enumerate(v):
                        w[i] += step * a
        if epoch in (0, 2, 5, 9):
            curve.append([epoch + 1, accuracy(train, score), accuracy(dev, score)])
    return score, {"weights": w, "curve": curve, "cpu": time.process_time() - start}


def gap(x, w):
    a, b = order(x, w)[:2]
    return w(x[a]) - w(x[b])


def calibrate(cal, w):
    if any(p != "cal" for p, _, _ in cal):
        raise ValueError("partition")
    rows = [(gap(x, w), order(x, w)[0] == y) for _, x, y in cal]
    a = b = 0.0
    for _ in range(300):
        errors = [(v, y - sigmoid(a * v + b)) for v, y in rows]
        a += 0.05 * (mean(v * e for v, e in errors) - 0.01 * a)
        b += 0.05 * mean(e for v, e in errors)
    return a, b


def anomaly(v):
    j = v[25::26].index(1)
    return [v[0], v[5], v[10], v[15], v[20]][j]


def report(cases, w, ab):
    start = time.perf_counter()
    rows = []
    for _, x, y in cases:
        keys = order(x, w)
        k = keys[0]
        a, b = ab
        confidence = sigmoid(a * (w(x[k]) - w(x[keys[1]])) + b)
        rows.append((y, k, keys.index(y) + 1 if y in keys else 999, confidence))
    latency = (time.perf_counter() - start) * 1000 / len(rows)
    bins = []
    for i in range(5):
        group = [(p, y == k) for y, k, r, p in rows if min(int(p * 5), 4) == i]
        if group:
            bins.append([len(group), *map(mean, zip(*group))])
    hits = [int(r == 1) for _, _, r, _ in rows]
    accepted = [r == 1 for _, _, r, p in rows if p >= 0.8]
    return {
        "n": len(rows),
        "jra": mean(hits),
        "recall": [mean(r <= i for _, _, r, _ in rows) for i in (1, 3, 5, 998)],
        "component": mean(y[0] == k[0] for y, k, r, p in rows),
        "fault": mean(y[1] == k[1] for y, k, r, p in rows),
        "reliability": bins,
        "brier": mean((p - (r == 1)) ** 2 for _, _, r, p in rows),
        "ece": sum(n * abs(p - q) for n, p, q in bins) / len(rows),
        "accepted": len(accepted),
        "correct": sum(accepted),
        "top20_hits": sum(
            r == 1
            for _, _, r, p in sorted(rows, key=lambda row: -row[3])[: len(rows) // 5]
        ),
        "ms": latency,
        "by_fault": {
            f: sum(r == 1 for y, k, r, p in rows if y[1] == f) for f in FAULTS
        },
    }, hits


def paired(cases, hits, base):
    groups = {}
    for (_, _, y), a, b in zip(cases, hits, base, strict=True):
        groups.setdefault(y, []).append(a - b)
    delta = list(map(mean, groups.values()))
    rng = random.Random(707)
    samples = sorted(mean(rng.choices(delta, k=len(delta))) for _ in range(2000))
    return [mean(delta), samples[49], samples[1949]]


def main():
    start = time.process_time()
    seen = {}
    cases, ob = load("OB", seen)
    train, dev, cal = ([r for r in cases if r[0] == p] for p in ("train", "dev", "cal"))
    models = {"anomaly": anomaly}
    runs = {}
    for pair in (False, True):
        for rate in (0.01, 0.05):
            name = f"{'pair' if pair else 'point'}-{rate}"
            models[name], runs[name] = fit(train, dev, pair, rate)
    winner = max(runs, key=lambda k: runs[k]["curve"][-1][-1])
    ab = {k: calibrate(cal, w) for k, w in models.items()}
    validation, ss = load("SS", seen)
    result = {
        "ob": ob,
        "ss": ss,
        "selected": winner,
        "fit": runs,
        "platt": ab,
        "validation": {},
        "ablation": {},
    }
    hits = {}
    for k, w in models.items():
        result["validation"][k], hits[k] = report(validation, w, ab[k])
    result["paired"] = paired(validation, hits[winner], hits["anomaly"])
    for channel in CHANNELS:

        def masked(v, channel=channel):
            v = v.copy()
            for offset in (0, 26, 52, 78, 104, 130):
                i = offset + CHANNELS.index(channel) * 5
                v[i : i + 5] = [0] * 5
            return models[winner](v)

        result["ablation"][channel] = accuracy(validation, masked)
    result["cpu"] = time.process_time() - start
    result["peak_bytes"] = (
        psutil.Process().memory_info().peak_wset
        if hasattr(psutil.Process().memory_info(), "peak_wset")
        else None
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
