"""Seeded development lab benchmark. Never reads the reserved replay corpus."""

import hashlib
import json
import random
from itertools import groupby
from pathlib import Path
from statistics import mean

from resurge.detection import fit, load


def dataset(seed=411, fast=True, balanced=True):
    rng = random.Random(seed)
    for run in range(90):
        if run == 30 and balanced:
            rng = random.Random(seed + 1)
        split = "train" if run < 20 else "validation" if run < 30 else "test"
        family = (
            "healthy"
            if run < 30
            else ("healthy", "noise", "outage", "config", "pressure", "latency")[
                run % 6
            ]
        )
        for tick in range(20):
            active = family not in ("healthy", "noise") and 5 <= tick < 15
            load_index = run // 6 if balanced and run >= 30 else run
            ms = max(10, rng.gauss(90 + load_index % 3 * 10, 20))
            if fast and (run // 6) % 2 == 0:
                ms = max(1, ms - 90)
            err = rng.choice([0.0, 0.0, 0.0, 0.01, 0.02])
            slow = 0.0
            if family == "noise" and tick % 4 == 0:
                ms += 240
                slow = 0.15
            if active:
                if family == "outage":
                    err = 1.0
                if family == "config":
                    err = rng.uniform(0.03, 0.18)
                if family == "pressure":
                    ms += rng.uniform(45, 110)
                if family == "latency":
                    ms += rng.uniform(100, 400)
                    slow = rng.uniform(0.1, 0.4) if ms > 250 else 0.0
            if balanced and run >= 30 and ms <= 250:
                slow = 0.0
            yield split, run, tick, (err, round(ms, 3), slow), family, active


def reference(rows):
    return fit(
        *[[r[3] for r in rows if r[0] == split] for split in ("train", "validation")]
    )


def report(rows, model):
    out = {}
    groups = [
        list(g) for _, g in groupby((r for r in rows if r[0] == "test"), lambda r: r[1])
    ]
    for i, name in enumerate(("fixed", "slo", "knn")):
        pairs = []
        families = {}
        delays = []
        starts = 0
        for group in groups:
            prev = 0
            firing = False
            hits = []
            family = group[0][4]
            for _, _, tick, x, _, truth in group:
                current = model.scores(x)[i]
                score = min(prev, current)
                prev = current
                pairs.append((score, truth))
                if score >= 1 and not firing:
                    starts += int(not truth)
                    if truth:
                        hits.append(tick)
                firing = score >= 1
            onset = next((r[2] for r in group if r[5]), None)
            if onset is not None:
                counts = families.setdefault(family, [0, 0])
                counts[1] += 1
                if hits:
                    counts[0] += 1
                    delays.append((hits[0] - onset + 1) * 30)
        n = sum(y for _, y in pairs)
        tp = sum(s >= 1 and y for s, y in pairs)
        alerts = sum(s >= 1 for s, y in pairs)
        area = a = b = 0
        for _, bucket in groupby(sorted(pairs, reverse=True), lambda p: p[0]):
            ys = [y for _, y in bucket]
            a += sum(ys)
            b += len(ys)
            area += sum(ys) * a / b / n
        out[name] = {
            "tp": tp,
            "fp": alerts - tp,
            "fn": n - tp,
            "precision": tp / max(1, alerts),
            "recall": tp / n,
            "f1": 2 * tp / (alerts + n),
            "average_precision": area,
            "false_starts_per_healthy_hour": starts * 120 / (len(pairs) - n),
            "detected_total": families,
            "mean_detected_seconds": mean(delays) if delays else None,
            "misses": 40 - len(delays),
        }
    return out


def main():
    rows = list(dataset())
    path = Path("artifacts")
    path.mkdir(exist_ok=True)
    raw = reference(rows).dump()
    data = json.dumps(rows, separators=(",", ":")).encode()
    digest = hashlib.sha256(raw).hexdigest()
    model = load(raw, digest)
    for kind, blob in [("model", raw), ("data", data)]:
        (path / f"p04-{kind}-{hashlib.sha256(blob).hexdigest()}.json").write_bytes(blob)
    print(
        json.dumps(
            {
                "model": digest,
                "data": hashlib.sha256(data).hexdigest(),
                "cutoff": model.cutoff,
                "metrics": report(rows, model),
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
