"""LEARN-02 CPU-only, offline comparison. Run as a script."""

import os

for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[key] = "1"

import hashlib
import json
import time
from pathlib import Path

import numpy as np
import psutil
from learn02_data import ROOT, features
from p07a_learn import FAULTS, anomaly, candidates, dot
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier

OUT = Path("research/learn-02")
SEED = 702


def load():
    records = json.loads((ROOT / "index.json").read_bytes())
    cases = []
    for r in records:
        with np.load(ROOT / (r["sha"] + ".npz")) as f:
            names = f["services"].tolist()
            x = f["x"]
        if hashlib.sha256(x.tobytes()).hexdigest() != r["grid"]:
            raise ValueError("grid")
        service, fault = r["y"]
        cases.append(
            (
                r,
                names,
                x,
                names.index(service) if service in names else -1,
                FAULTS.index(fault),
            )
        )
    return cases


def original(names, x, weights):
    data = {}
    for name, values in zip(names, x, strict=True):
        data[name] = {}
        for channel, row in zip(
            ("cpu", "mem", "latency", "error", "load"), values, strict=True
        ):
            b, a = row[:30], row[30:]
            b, a = b[np.isfinite(b)], a[np.isfinite(a)]
            if min(len(b), len(a)) < 5:
                continue
            z = (
                np.clip(
                    (a - b.mean()) / max(b.std(), abs(b.mean()) * 0.01, 1e-9), -8, 8
                )
                / 8
            )
            data[name][channel] = (z.mean(), z.max(), z[:5].mean(), z.min(), 1)
    v = list(candidates(data).values())
    return np.array([dot(weights, i) for i in v]).reshape(-1, 5), np.array(
        [anomaly(i) for i in v]
    ).reshape(-1, 5)


def model(kind):
    if kind == "tree":
        return DecisionTreeClassifier(
            max_depth=5, min_samples_leaf=4, random_state=SEED
        )
    if kind == "forest":
        return RandomForestClassifier(
            n_estimators=80, min_samples_leaf=2, n_jobs=1, random_state=SEED
        )
    if kind == "boost":
        return GradientBoostingClassifier(
            n_estimators=40, max_depth=2, learning_rate=0.08, random_state=SEED
        )
    return LogisticRegression(
        C=0.5, max_iter=500, class_weight="balanced", random_state=SEED
    )


def fit(kind, rows):
    a, b = model(kind), model(kind)
    xs, ys, ms, fs = [], [], [], []
    for r, x, i, j in rows:
        if r["split"] != "train":
            raise ValueError("split")
        if i < 0:
            continue
        ms.append(x[i])
        fs.append(j)
        if kind == "pair":
            d = x[i] - np.delete(x, i, axis=0)
            xs.extend([d, -d])
            ys.extend([np.ones(len(d)), np.zeros(len(d))])
        else:
            xs.append(x)
            ys.append(np.arange(len(x)) == i)
    a.fit(np.vstack(xs), np.concatenate(ys))
    b.fit(ms, fs)
    return a, b


def predict(models, rows):
    a, b = models
    X = np.vstack([x for _, x, _, _ in rows])
    p = a.predict_proba(X)[:, 1]
    q = b.predict_proba(X)
    return np.split(
        np.column_stack((p, q)), np.cumsum([len(x) for _, x, _, _ in rows])[:-1]
    )


def joint(v):
    # Strict two-stage order: component first, mechanism within each component.
    rank = np.argsort(np.argsort(v[:, 0], kind="stable"), kind="stable")
    return rank[:, None] + v[:, 1:] * 0.999


def hybrid(v, old):
    s = np.full_like(old, -1.0, dtype=float)
    top = np.argsort(-old.ravel(), kind="stable")[:5]
    s.flat[top] = (v[:, 0, None] * v[:, 1:]).ravel()[top]
    return s


def evaluate(scores, cases):
    out = []
    for s, (_, _, _, i, j) in zip(scores, cases, strict=True):
        order = np.argsort(-s.ravel(), kind="stable")
        u, v = divmod(int(order[0]), 5)
        rank = int(np.argmax(order == 5 * i + j)) + 1 if i >= 0 else 999
        out.append((u == i, v == j, rank, j, v, s.flat[order[0]] - s.flat[order[1]]))
    return np.array(out)


def summary(rows, cal):
    a, b, rank, j, v, gap = rows.T
    good = rank == 1
    y = cal[:, 2] == 1
    if len(set(y)) == 1:
        p = np.full(len(rows), y.mean())
    else:
        p = (
            LogisticRegression(C=1)
            .fit(cal[:, 5:6], y)
            .predict_proba(gap[:, None])[:, 1]
        )
    matrix = np.zeros((5, 5), int)
    np.add.at(matrix, (j.astype(int), v.astype(int)), 1)
    bins = []
    for i in range(5):
        ix = np.minimum((5 * p).astype(int), 4) == i
        if ix.any():
            bins.append([int(ix.sum()), p[ix].mean(), good[ix].mean()])
    # Fractional ties at cutoff.
    risks = []
    for k in (25, 63, 100):
        threshold = np.sort(p)[-k]
        risks.append(
            1
            - (
                good[p > threshold].sum()
                + good[p == threshold].mean() * (k - (p > threshold).sum())
            )
            / k
        )
    return {
        "jra": good.mean(),
        "component": a.mean(),
        "fault": b.mean(),
        "recall": [(rank <= k).mean() for k in (1, 3, 5, 998)],
        "confusion": matrix.tolist(),
        "brier": np.mean((p - good) ** 2),
        "ece": sum(n * abs(c - h) for n, c, h in bins) / len(p),
        "bins": bins,
        "risks": risks,
        "accepted": int((p >= 0.8).sum()),
        "wrong": int(((p >= 0.8) & ~good).sum()),
    }


def bootstrap(diff, groups):
    means = np.array([diff[np.array(groups) == k].mean() for k in sorted(set(groups))])
    samples = (
        np.random.default_rng(SEED).choice(means, size=(4000, len(means))).mean(axis=1)
    )
    return [diff.mean(), *np.quantile(samples, [0.025, 0.975])]


def main():
    start = time.process_time()
    cases = load()
    ix = {
        s: np.array([r["split"] == s for r, *_ in cases])
        for s in ("train", "dev", "cal", "validation")
    }
    train, dev, cal, val = ix.values()
    if list(map(np.sum, ix.values())) != [150, 50, 50, 125]:
        raise ValueError("split sizes")
    weights = json.loads(Path("research/learn-01/metrics.json").read_bytes())["fit"][
        "pair-0.05"
    ]["weights"]
    old, rule = zip(*(original(names, x, weights) for _, names, x, _, _ in cases))
    scores = {"legacy": old, "anomaly": rule}
    output = {"curves": {}, "timing": {}, "results": {}, "distribution": {}}

    def transform(mode="auto", robust=True):
        return [(r, features(x, mode, robust), i, j) for r, _, x, i, j in cases]

    rows = transform()
    from learn02_data import convert

    for system in ("OB", "SS", "TT"):
        local = [(x, i, j) for r, _, x, i, j in cases if r["system"] == system]
        output["distribution"][system] = {
            "changed": [
                sum(
                    not np.array_equal(
                        x[:, k], convert(x, "auto")[:, k], equal_nan=True
                    )
                    for x, _, _ in local
                )
                for k in range(5)
            ],
            "decreases": [
                int(sum(np.sum(np.diff(x[:, k], axis=1) < 0) for x, _, _ in local))
                for k in range(5)
            ],
            "missing": [
                np.mean([np.isnan(x[:, k]).mean() for x, _, _ in local])
                for k in range(5)
            ],
            "median_by_fault": [
                np.median(
                    [
                        v[i, ::10]
                        for r, v, i, j in rows
                        if r["system"] == system and j == f and i >= 0
                    ],
                    axis=0,
                ).tolist()
                for f in range(5)
            ],
            "legacy_confusion": summary(
                evaluate(old, cases)[[r["system"] == system for r, *_ in cases]],
                evaluate(old, cases)[cal],
            )["confusion"],
        }

    def run(kind, data, n=5):
        # Every service-mechanism group contributes the same prefix of repeats.
        from collections import Counter

        seen = Counter()
        sub = []
        for row, keep in zip(data, train, strict=True):
            if keep:
                key = tuple(row[0]["y"])
                seen[key] += 1
                if seen[key] <= n:
                    sub.append(row)
        if len(sub) != 30 * n:
            raise ValueError("imbalanced prefix")
        t = time.process_time()
        models = fit(kind, sub)
        cost = time.process_time() - t
        t = time.perf_counter()
        pred = predict(models, data)
        return pred, cost, 1000 * (time.perf_counter() - t) / len(data), models

    kinds = ["logit", "tree", "forest", "boost", "pair"]
    preds = {}
    for kind in kinds:
        curve = []
        for n in (1, 3, 5):
            pred, cost, ms, _models = run(kind, rows, n)
            s = list(map(joint, pred))
            hit = evaluate(s, cases)[:, 2] == 1
            curve.append([30 * n, hit[train].mean(), hit[dev].mean(), cost, ms])
        output["curves"][kind] = curve
        preds[kind] = pred
        scores[kind] = s
    winner = max(kinds, key=lambda k: output["curves"][k][-1][2])
    output["chosen"] = winner
    output["oracle_mechanism"] = {
        kind: float(
            np.mean(
                [
                    i >= 0 and np.argmax(v[i, 1:]) == j
                    for v, (_, _, _, i, j), keep in zip(pred, cases, val, strict=True)
                    if keep
                ]
            )
        )
        for kind, pred in preds.items()
    }
    output["legacy_top5_recovered"] = int(
        sum(
            (evaluate(old, cases)[val, 2] > 1)
            & (evaluate(old, cases)[val, 2] <= 5)
            & (
                evaluate(
                    [hybrid(v, o) for v, o in zip(preds[winner], old, strict=True)],
                    cases,
                )[val, 2]
                == 1
            )
        )
    )
    scores["hybrid"] = [hybrid(v, o) for v, o in zip(preds[winner], old, strict=True)]
    for mode, robust in (("raw", True), ("force", True), ("auto", False)):
        pred, cost, ms, _ = run(winner, transform(mode, robust))
        key = mode if robust else "standard"
        scores[key] = list(map(joint, pred))
        output["timing"][key] = [cost, ms]
    # Request all three additional channels only if the cheap pass is uncertain.
    cheap = []
    for r, _, x, i, j in cases:
        partial = x.copy()
        partial[:, 2:] = np.nan
        cheap.append((r, features(partial), i, j))
    first, cost, ms, _ = run(winner, cheap)
    output["timing"]["cheap"] = [cost, ms]
    scores["cheap"] = list(map(joint, first))
    need = np.array([v[v[:, 0].argmax(), 1:].max() < 0.8 for v in first])
    scores["adaptive"] = [
        scores[winner][i] if more else scores["cheap"][i] for i, more in enumerate(need)
    ]
    output["reads"] = 2 + 3 * need[val].mean()
    hits = {}
    groups = ["/".join(r["y"]) for r, *_ in cases if r["split"] == "validation"]
    for k, s in scores.items():
        rows2 = evaluate(s, cases)
        result = summary(rows2[val], rows2[cal])
        result["dev"] = (rows2[dev, 2] == 1).mean()
        result["cal"] = (rows2[cal, 2] == 1).mean()
        output["results"][k] = result
        hits[k] = (rows2[val, 2] == 1).astype(int)
    output["paired"] = {k: bootstrap(hits[winner] - hits[k], groups) for k in hits}
    output["cpu"] = time.process_time() - start
    output["peak"] = getattr(psutil.Process().memory_info(), "peak_wset", None)
    print(json.dumps(output, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
