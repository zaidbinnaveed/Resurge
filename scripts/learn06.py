"""Offline joint ranking on paired LEARN-06 observations."""

import os

for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[key] = "1"

import json
import time
from pathlib import Path

import numpy as np
from learn05 import TARGETS, channels, decide
from learn06_lab import plan
from scipy.special import softmax
from sklearn.linear_model import LogisticRegression

ROOT = Path("research/learn-06")


def observe(pair, mask, windows):
    raw = np.array([[x[1:3] for x in pair]], float)
    assert raw.shape == (1, 2, 2, 15) and np.isfinite(raw).all()
    parts = channels(raw)
    parts.pop(mask, None)
    old = {k: decide(k, parts.get, None)[0] for k in ("direct", "weak-rule")}
    rows = []
    rule = []
    reads = []
    normal = True
    for i in range(2):
        b, a = parts["client"][0, i]
        lag = a[1] - b[1]
        failures = a[3]
        extra = reject = rtt = broken = explicit = deadline = np.nan
        sync = quota = delay = reset = endpoint = 0.0
        if "file" in parts:
            before, after = parts["file"][0, i]
            extra = after[0] / max(before[0], 8192) - 1
            reject = after[3]
            sync = max(0, extra) * (1 + 0.2 * (lag > 0.5))
            quota = 4.0 * (reject > 0 and failures > 0)
            normal &= abs(extra) < 0.2 and reject == 0
        if "tcp" in parts:
            before, after = parts["tcp"][0, i]
            rtt = after[0] - before[0]
            broken = after[2] - before[2]
            explicit, deadline = after[3:5]
            reset = min(3, max(0, broken)) * (failures > 0)
            delay = 2.5 * (rtt > 1.4 and lag > 1 and deadline == 0 and explicit == 0)
            normal &= after[5] > 0 and sum(after[2:5]) == 0 and abs(rtt) < 1.4
        # Query independent socket state only for sustained failed requests.
        checked = failures >= 10
        absent = checked and pair[i][3] == 0
        if checked:
            reads.append([i, pair[i][3]])
        if absent or explicit > 0:
            endpoint = 6.0
        normal &= failures == 0 and abs(lag) < 1.5
        # Weak residual hypotheses when the corresponding source is unavailable.
        if mask == "file":
            quota = 1.5 * (
                failures >= 2 and broken <= 0 and deadline == 0 and explicit == 0
            )
            sync = min(0.8, max(0, lag - rtt) / 3)
        if mask == "tcp":
            reset = 1.5 * (failures > 0 and reject == 0)
            delay = min(2.0, max(0, lag) / 2) * (failures == 0)
        rule.extend([sync, quota, delay, reset, endpoint])
        rows.append(
            [
                np.clip(lag, -5, 10),
                failures / 3,
                np.clip((a[2] - b[2]) / 10, -3, 6),
                extra,
                reject,
                rtt,
                broken,
                explicit,
                deadline,
                int(absent),
                int(windows),
            ]
        )
    missing = mask in ("file", "tcp")
    healthy = bool(normal and not missing)
    if max(rule) == 0 and not healthy:
        # Keep unresolved rankings separate from submitted diagnoses.
        for i, row in enumerate(rows):
            rule[5 * i + (2 if mask == "tcp" else 0)] = 0.01 + max(0, row[0]) * 0.01
    old["rule"] = softmax(3 * np.r_[rule, 0.3 if healthy else -10])
    return old, rows, healthy, reads, sum(x > 0.25 for x in rule) > 1


def weights(m):
    return {"classes": m.classes_, "coef": m.coef_, "intercept": m.intercept_}


def fit(x, y, train, missing, kind):
    # Each service predicts five mechanisms or local normality.
    local = np.where(y[:, None] // 5 == np.arange(2), y[:, None] % 5, 5)
    med = np.nanmedian(x[train], axis=(0, 1))
    z = np.where(np.isnan(x), med, x)
    use = train
    if kind == "target":
        z = np.concatenate([z, np.isnan(x)], axis=2)
        use = train & missing
    mean = z[use].mean(axis=(0, 1))
    sd = z[use].std(axis=(0, 1)).clip(0.1)
    z = ((z - mean) / sd).clip(-5, 5)
    cfg = {"median": med, "mean": mean, "sd": sd}
    if kind == "stat":
        # Laplace smoothed categorical naive Bayes.
        bins = np.digitize(z, [-0.5, 0.5, 1.5])
        counts = np.ones((6, z.shape[-1], 4))
        for row, c in zip(
            bins[use].reshape(-1, z.shape[-1]), local[use].ravel(), strict=True
        ):
            counts[c, np.arange(len(row)), row] += 1
        cfg["counts"] = counts
        prob = counts / counts.sum(axis=2, keepdims=True)
        logits = sum(
            np.log(prob[:, j, bins[:, :, j]]).transpose(1, 2, 0)
            for j in range(z.shape[-1])
        )
        logits += np.log(counts[:, 0].sum(axis=1))
        p = softmax(logits, axis=2)
    else:
        model = LogisticRegression(C=0.5, max_iter=500).fit(
            z[use].reshape(-1, z.shape[-1]), local[use].ravel()
        )
        cfg.update(weights(model))
        p = model.predict_proba(z.reshape(-1, z.shape[-1])).reshape(-1, 2, 6)
    return np.column_stack(
        [
            p[:, 0, :5] * p[:, 1, 5, None],
            p[:, 1, :5] * p[:, 0, 5, None],
            p[:, 0, 5] * p[:, 1, 5],
        ]
    ), cfg


def risk(conf, hit, k):
    cutoff = np.sort(conf)[-k]
    above = conf > cutoff
    return 1 - (hit[above].sum() + (k - above.sum()) * hit[conf == cutoff].mean()) / k


def interval(diff, styles, conditions):
    rng = np.random.default_rng(706)
    d = diff.reshape(-1, 2).mean(axis=1)
    total = np.zeros(5000)
    for s in sorted(set(styles)):
        for c in sorted(set(conditions)):
            v = d[(styles == s) & (conditions == c)]
            if len(v):
                total += rng.choice(v, (5000, len(v))).sum(axis=1)
    return [d.mean(), *np.percentile(total / len(d), [2.5, 97.5])]


def run():
    manifest = list(plan())
    records = [
        json.loads((ROOT / (osname + ".json")).read_text())
        for osname in ("Windows", "Linux")
    ]
    assert all(
        len(r) == 146 and r[0][0] == name
        for r, name in zip(records, ("Windows", "Linux"), strict=True)
    )
    obs = []
    for j, r in enumerate(manifest):
        for k, data in enumerate(records):
            seed, *pair = data[j + 1]
            assert seed == r["seed"]
            obs.append(observe(pair, r["condition"], k == 0))
    rows = [r for r in manifest for _ in range(2)]
    y = np.array(
        [
            10
            if r["fault"] == "healthy"
            else 5 * r["target"] + TARGETS.index(r["fault"])
            for r in rows
        ]
    )
    split, cond, style = [
        np.array([r[key] for r in rows]) for key in ("split", "condition", "style")
    ]
    train, cal, test = [split == k for k in ("train", "cal", "test")]
    missing = np.isin(cond, ["tcp", "file"])
    old, x, healthy, reads, conflict = zip(*obs, strict=True)
    x = np.array(x)
    q = {key: np.stack([a[key] for a in old]) for key in old[0]}
    params = {}
    curves = {}
    for kind in ("stat", "median", "target"):
        curves[kind] = []
        for n in (48, 72, 96):
            use = train & (np.arange(len(y)) < n)
            p, cfg = fit(x, y, use, missing, kind)
            params[kind + str(n)] = cfg
            p[~np.array(healthy), 10] = 0
            for i in range(2):
                p[~((x[:, i, 7] > 0) | (x[:, i, 9] > 0)), 5 * i + 4] = 0
            p /= p.sum(axis=1, keepdims=True)
            if kind == "target":
                p[~missing] = q["rule"][~missing]
            hit = p.argmax(axis=1) == y
            curves[kind].append(
                [n, hit[use].mean(), hit[train & ~use].mean() if n < 96 else None]
            )
        q[kind] = p
    metrics = {}
    hits = {}
    traces = {}
    groups = {
        "all": test,
        "hard": test & (cond != "clean"),
        "missing": test & missing,
        "conflict": test & conflict,
        "Windows": test & (np.arange(len(y)) % 2 == 0),
        "Linux": test & (np.arange(len(y)) % 2 == 1),
    }
    for key in sorted(set(cond) | set(style[test])):
        groups[key] = test & ((cond == key) | (style == key))
    for key, p in q.items():
        rank = np.argsort(-p, axis=1, kind="stable")
        pred = rank[:, 0]
        h = hits[key] = pred == y
        inputs = np.column_stack([p.max(axis=1), missing, conflict, healthy])
        if len(np.unique(h[cal])) == 1:
            confidence = np.full(len(y), (h[cal].sum() + 1) / (cal.sum() + 2))
            params[key + "Cal"] = confidence[0]
        else:
            m = LogisticRegression().fit(inputs[cal], h[cal])
            params[key + "Cal"] = weights(m)
            confidence = m.predict_proba(inputs)[:, 1]
        if key in ("target", "rule", "median", "stat"):
            # An unresolved conflict or weak-only evidence cannot close a case.
            supported = (q["rule"].max(axis=1) > 0.25) & (
                pred == q["rule"].argmax(axis=1)
            )
            confidence[~supported | np.array(conflict)] = np.minimum(
                0.79, confidence[~supported | np.array(conflict)]
            )
        submitted = test & (confidence >= 0.8)
        traces[key] = {"scores": p, "confidence": confidence}
        metrics[key] = {
            "hits": {g: [h[v].sum(), v.sum()] for g, v in groups.items()},
            "top2Missing": (rank[test & missing, :2] == y[test & missing, None])
            .any(axis=1)
            .sum(),
            "falseHealthy": (test & (pred == 10) & (y != 10)).sum(),
            "alarms": (test & (pred != 10) & (y == 10)).sum(),
            "brier": np.mean((confidence[test] - h[test]) ** 2),
            "submitted": [submitted.sum(), (~h & submitted).sum()],
            "risk": [risk(confidence[test], h[test], k) for k in (72, 108, 130)],
        }
    comparisons = {}
    for key in old[0]:
        diff = hits["target"].astype(int) - hits[key]
        comparisons[key] = {
            g: interval(diff[v], style[v][::2], cond[v][::2])
            for g, v in groups.items()
            if g in ("all", "hard")
        }
    return (
        {"metrics": metrics, "comparisons": comparisons, "curves": curves},
        params,
        {
            "traces": traces,
            "reads": reads,
            "healthy": healthy,
            "conflict": conflict,
            "y": y,
        },
        manifest,
    )


if __name__ == "__main__":
    start = time.process_time()
    for name, value in zip(
        ("metrics", "weights", "traces", "manifest"), run(), strict=True
    ):
        Path("artifacts/l06-" + name + ".json").write_text(
            json.dumps(value, default=lambda x: x.tolist(), allow_nan=False, indent=2)
        )
    print(time.process_time() - start)
