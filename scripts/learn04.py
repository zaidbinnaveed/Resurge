"""LEARN-04 offline replay. No cluster credentials or policy writes."""

import os

for var in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[var] = "1"

import gzip
import hashlib
import json
import sqlite3
import tempfile
import time
from pathlib import Path

import numpy as np
import psutil
from learn03 import entropy, parameters
from learn04_lab import parse, plan
from scipy.special import softmax
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression

ROOT = Path("research/learn-04")
SEED = 704
KINDS = ("logit", "forest", "boost")
GROUPS = {"client": slice(0, 5), "file": slice(5, 9), "tcp": slice(9, 15)}


def dataset():
    rows = json.loads((ROOT / "manifest.json").read_bytes())
    if rows != list(plan()):
        raise ValueError("plan drift")
    raw = json.loads((ROOT / "observations.json").read_bytes())
    if len(raw) != len(rows):
        raise ValueError("size")
    seen = set()
    samples = []
    for record, r in zip(raw, rows, strict=True):
        if record[:2] != [r["batch"], r["slot"]] or len(record) != 4:
            raise ValueError("identity")
        sample = [parse(json.dumps(v))[1:] for v in record[2:]]
        key = hashlib.sha256(json.dumps(sample).encode()).hexdigest()
        if key in seen:
            raise ValueError("duplicate")
        seen.add(key)
        samples.append(sample)
    y = np.array(
        [
            10
            if r["fault"] == "healthy"
            else 5 * r["target"]
            + ["sync", "quota", "delay", "reset", "refused"].index(r["fault"])
            for r in rows
        ]
    )
    return np.array(samples, float), y, np.array([r["split"] for r in rows])


def channels(raw):
    return {k: raw[:, :, :, s] for k, s in GROUPS.items()}


def features(parts):
    arrays = []
    for k in GROUPS:
        if k not in parts:
            continue
        x = parts[k].copy()
        if k == "tcp":
            # Service responses per connection rather than fanout-dependent counts.
            x[:, :, :, 2:5] /= np.maximum(1, x[:, :, :, 5:])
            x = x[:, :, :, :5]
        floor = {
            "client": [0.01, 0.1, 0.1, 1, 0.001],
            "file": [8192, 0.03, 0.03, 1],
            "tcp": [0.1, 0.1, 0.03, 0.03, 0.03],
        }[k]
        b, a = x[:, :, 0], x[:, :, 1]
        arrays.append(np.log((a + floor) / (b + floor)))
    z = np.concatenate(arrays, axis=2)
    return np.concatenate([z, z - z[:, ::-1]], axis=2)


def train(kind, parts, y, split):
    if not np.all(split == "train") or np.isin(y, [4, 9]).any():
        raise ValueError("unauthorized training")
    m = {
        "logit": LogisticRegression(C=0.5, max_iter=500, random_state=SEED),
        "forest": RandomForestClassifier(
            n_estimators=80, min_samples_leaf=2, random_state=SEED, n_jobs=1
        ),
        "boost": GradientBoostingClassifier(
            n_estimators=30, max_depth=2, learning_rate=0.08, random_state=SEED
        ),
    }[kind]
    z = features(parts)
    labels = np.where(np.arange(2) == y[:, None] // 5, y[:, None] % 5, 4)
    m.fit(z.reshape(2 * len(z), -1), labels.ravel())
    if m.classes_.tolist() != list(range(5)):
        raise ValueError("incomplete classes")
    return m


def predict(m, parts):
    z = features(parts)
    p = np.maximum(1e-8, m.predict_proba(z.reshape(2 * len(z), -1)).reshape(-1, 2, 5))
    scores = np.zeros((len(z), 11))
    for i in range(2):
        scores[:, 5 * i : 5 * i + 4] = p[:, i, :4] * p[:, 1 - i, 4, None]
    scores[:, 10] = p[:, 0, 4] * p[:, 1, 4]
    return scores / scores.sum(axis=1, keepdims=True)


def override(p, parts):
    if "tcp" not in parts:
        return p
    p = p.copy()
    t = parts["tcp"][:, :, 1]
    refused = t[:, :, 3] / np.maximum(1, t[:, :, 5])
    for i in range(2):
        mask = refused[:, i] > 0.5
        p[mask] *= 0.01
        p[mask, 5 * i + 4] = 0.99
    return p


def evidence(parts):
    # Unit scores at predeclared change thresholds.
    s = np.zeros((len(next(iter(parts.values()))), 11))
    s[:, 10] = 1
    for i in range(2):
        if "file" in parts:
            b, a = parts["file"][:, i, 0], parts["file"][:, i, 1]
            s[:, 5 * i] = np.maximum(0, a[:, 0] / np.maximum(b[:, 0], 8192) - 1) / 0.6
            s[:, 5 * i + 1] = np.minimum(5, a[:, 3] * 2)
        if "tcp" in parts:
            b, a = parts["tcp"][:, i, 0], parts["tcp"][:, i, 1]
            s[:, 5 * i + 2] = np.maximum(0, a[:, 0] - b[:, 0]) / 3
            s[:, 5 * i + 3] = (
                np.maximum(0, a[:, 2] / a[:, 5] - b[:, 2] / b[:, 5]) / 0.12
            )
            s[:, 5 * i + 4] = 8 * a[:, 3] / a[:, 5]
    return softmax(2 * s, axis=1)


def tables(parts, y):
    out = []
    for group in ("file", "tcp"):
        counts = np.full((11, 11), 0.25)
        outcome = evidence({group: parts[group]}).argmax(axis=1)
        np.add.at(counts, (y, outcome), 1)
        out.append(counts / counts.sum(axis=1, keepdims=True))
    return out


def choose(prior, likelihood):
    gain = np.stack(
        [entropy(prior @ table) - prior @ entropy(table) for table in likelihood],
        axis=1,
    )
    return np.argmax(gain, axis=1), gain.max(axis=1)


def write_store(path, raw):
    db = sqlite3.connect(path)
    try:
        db.execute(
            "CREATE TABLE telemetry (trial INTEGER, channel TEXT, payload TEXT, PRIMARY KEY(trial,channel))"
        )
        for key, x in channels(raw).items():
            db.executemany(
                "INSERT INTO telemetry VALUES(?,?,?)",
                [(i, key, json.dumps(v.tolist())) for i, v in enumerate(x)],
            )
        db.commit()
    finally:
        db.close()


def replay(db, models, likelihood, mode, i, random_choice):
    calls = []
    parts = {}
    start = time.perf_counter_ns()

    def read(group):
        t = time.perf_counter_ns()
        content = db.execute(
            "SELECT payload FROM telemetry WHERE trial=? AND channel=?", (int(i), group)
        ).fetchone()[0]
        parts[group] = np.array([json.loads(content)], float)
        calls.append([group, len(content), time.perf_counter_ns() - t])

    if mode == "direct":
        read("file")
        read("tcp")
        p = evidence(parts)[0]
        return p, [calls, time.perf_counter_ns() - start, 0.0]
    read("client")
    g = 0.0
    if mode == "entropy":
        action, gain = choose(predict(models["client"], parts), likelihood)
        group = ("file", "tcp")[int(action[0])]
        g = gain[0]
    elif mode == "random":
        group = ("file", "tcp")[random_choice]
    else:
        group = mode
    if group == "full":
        read("file")
        read("tcp")
    elif group != "client":
        read(group)
    p = override(predict(models[group], parts), parts)[0]
    return p, [calls, time.perf_counter_ns() - start, g]


def classify(y):
    return np.where(y == 10, 5, y % 5)


def report(p, y, split):
    cal = split == "cal"
    val = split == "validation"
    if not cal.any() or not val.any():
        raise ValueError("partition")
    rank = np.argsort(-p, axis=1, kind="stable")
    top = rank[:, 0]
    good = top == y
    gap = np.take_along_axis(p, rank[:, :2], axis=1)
    gap = (gap[:, 0] - gap[:, 1])[:, None]
    if np.unique(good[cal]).size == 2:
        sigmoid = LogisticRegression(C=1, max_iter=500).fit(gap[cal], good[cal])
        conf = sigmoid.predict_proba(gap[val])[:, 1]
        param = parameters(sigmoid)
    else:
        conf = np.full(val.sum(), (good[cal].sum() + 1) / (cal.sum() + 2))
        param = {"constant": conf[0]}
    h = good[val]
    pred = top[val]
    yy = y[val]
    cm = np.zeros((6, 6), int)
    np.add.at(cm, (classify(yy), classify(pred)), 1)
    risks = []
    for k in (8, 15, 23):
        cut = np.sort(conf)[-k]
        risks.append(
            1
            - (h[conf > cut].sum() + h[conf == cut].mean() * (k - (conf > cut).sum()))
            / k
        )
    bins = []
    for k in range(5):
        mask = np.minimum((5 * conf).astype(int), 4) == k
        if mask.any():
            bins.append([int(mask.sum()), conf[mask].mean(), h[mask].mean()])
    return {
        "jra": h.mean(),
        "dev": good[split == "dev"].mean(),
        "cal_hits": int(good[cal].sum()),
        "component": (pred // 5 == yy // 5).mean(),
        "mechanism": (classify(pred) == classify(yy)).mean(),
        "recall": [
            np.any(rank[val, :k] == yy[:, None], axis=1).mean() for k in (1, 3, 5)
        ],
        "hits": [int(h[classify(yy) == i].sum()) for i in range(6)],
        "matrix": cm.tolist(),
        "risk": risks,
        "bins": bins,
        "brier": np.mean((conf - h) ** 2),
        "uncalibrated_brier": np.mean((p[val].max(axis=1) - h) ** 2),
        "ece": sum(n * abs(c - a) for n, c, a in bins) / len(h),
        "accepted": int((conf >= 0.8).sum()),
        "wrong": int(((conf >= 0.8) & ~h).sum()),
        "confidence": conf.tolist(),
        "parameters": param,
        "ranking": rank[val].tolist(),
    }, h.astype(int)


def run(raw, y, split):
    start = time.process_time()
    tr, dev, cal, val = [split == s for s in ("train", "dev", "cal", "validation")]
    if [int(x.sum()) for x in (tr, dev, cal, val)] != [45, 15, 30, 30]:
        raise ValueError("split sizes")
    data = channels(raw)
    groups = {
        "client": ["client"],
        "file": ["client", "file"],
        "tcp": ["client", "tcp"],
        "full": list(GROUPS),
    }
    arms = {}
    models = {}
    weights = {}
    result = {"curves": {}, "selection": {}, "arms": {}, "training_s": {}}

    def learn(kind, group, n):
        key = f"{kind}-{group}-{n}"
        ix = np.flatnonzero(tr)[:n]
        parts = {k: data[k] for k in groups[group]}
        t = time.perf_counter()
        m = train(kind, {k: v[ix] for k, v in parts.items()}, y[ix], split[ix])
        result["training_s"][key] = time.perf_counter() - t
        weights[key] = parameters(m)
        return m, predict(m, parts)

    for kind in KINDS:
        curve = []
        for n in (15, 30, 45):
            model, p = learn(kind, "full", n)
            hit = p.argmax(axis=1) == y
            curve.append([n, hit[np.flatnonzero(tr)[:n]].mean(), hit[dev].mean()])
        result["curves"][kind] = curve
        result["selection"][kind] = [
            hit[dev].mean(),
            np.mean(((p[dev] - np.eye(11)[y[dev]]) ** 2).sum(axis=1)),
        ]
        models[kind] = model
        arms[kind] = p
        arms[kind + "-override"] = override(p, data)
    chosen = max(
        KINDS, key=lambda k: (result["selection"][k][0], -result["selection"][k][1])
    )
    result["chosen"] = chosen
    selected = {"full": models[chosen]}
    for g in ("client", "file", "tcp"):
        selected[g], arms["raw-" + g] = learn(chosen, g, 45)
    lookup = tables({k: x[tr] for k, x in data.items()}, y[tr])
    weights["action_tables"] = [v.tolist() for v in lookup]
    arms["direct"] = evidence(data)
    # Remove benign-pause-sensitive maxima as a targeted feature ablation.
    reduced = raw.copy()
    reduced[:, :, :, [2, 7, 10]] = 0
    partial = channels(reduced)
    m = train(chosen, {k: v[tr] for k, v in partial.items()}, y[tr], split[tr])
    weights["no-max"] = parameters(m)
    arms["no-max"] = override(predict(m, partial), partial)
    timings = {}
    modes = ["full", "client", "file", "tcp", "random", "entropy", "direct"]
    rng = np.random.default_rng(SEED)
    random_choice = rng.integers(0, 2, len(y))
    order = np.flatnonzero(~tr)
    with tempfile.NamedTemporaryFile(
        dir="artifacts", suffix=".db", delete_on_close=False
    ) as file:
        path = Path(file.name).resolve()
        file.close()
        write_store(path, raw)
        db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
        try:
            db.execute("PRAGMA query_only=ON")
            for key in modes:
                arms["read-" + key] = np.zeros((len(y), 11))
                timings[key] = []
            for i in order:
                for key in rng.permutation(modes):
                    p, trace = replay(
                        db, selected, lookup, key, i, int(random_choice[i])
                    )
                    arms["read-" + key][i] = p
                    if val[i]:
                        timings[str(key)].append(trace)
        finally:
            db.close()
    for key, expected in (
        ("full", arms[chosen + "-override"]),
        ("client", arms["raw-client"]),
        ("direct", arms["direct"]),
    ):
        np.testing.assert_allclose(
            arms["read-" + key][order], expected[order], atol=1e-9
        )
    hits = {}
    for key, p in arms.items():
        result["arms"][key], hits[key] = report(p, y, split)
    result["paired"] = {}
    draws = np.random.default_rng(SEED).integers(0, 10, (4000, 10))
    for key, h in hits.items():
        delta = (hits["read-full"] - h).reshape(10, 3).mean(axis=1)
        result["paired"][key] = [
            delta.mean(),
            *np.quantile(delta[draws].mean(axis=1), [0.025, 0.975]),
        ]
    result["latency"] = {}
    for key, traces in timings.items():
        elapsed = [t / 1e6 for calls, t, g in traces]
        calls = [c for trace, t, g in traces for c in trace]
        result["latency"][key] = {
            "count": len(calls),
            "bytes": sum(c[1] for c in calls),
            "median_call_ms": np.median([c[2] / 1e6 for c in calls]),
            "median_total_ms": np.median(elapsed),
            "p95_total_ms": np.quantile(elapsed, 0.95),
        }
    result["actions"] = [[c[0] for c in calls] for calls, t, g in timings["entropy"]]
    result["expected_nats"] = np.mean([g for calls, t, g in timings["entropy"]])
    result["cpu"] = time.process_time() - start
    result["peak"] = getattr(psutil.Process().memory_info(), "peak_wset", None)
    return result, weights, timings


if __name__ == "__main__":
    result, weights, times = run(*dataset())
    blob = json.dumps(
        weights, sort_keys=True, allow_nan=False, separators=(",", ":")
    ).encode()
    result["parameters_sha256"] = hashlib.sha256(blob).hexdigest()
    Path("artifacts/learn04-parameters.json.gz").write_bytes(
        gzip.compress(blob, mtime=0)
    )
    Path("artifacts/learn04-latency.json").write_text(json.dumps(times))
    print(json.dumps(result, indent=2, allow_nan=False))
