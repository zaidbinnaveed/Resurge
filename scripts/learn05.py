"""LEARN-05 selective replay. Only measured channels reach the policies."""

import os

for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[key] = "1"
import gzip
import hashlib
import json
import sqlite3
import tempfile
import time
from pathlib import Path

import numpy as np
import psutil
from learn03 import parameters
from learn04 import channels, classify, evidence, features, override, predict
from learn05_lab import parse, plan
from scipy.special import softmax
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression

ROOT = Path("research/learn-05")
SEED = 705
KINDS = ("logit", "forest", "boost")
STATES = ("decisive", "ambiguous", "incomplete", "contradictory")
TARGETS = ("sync", "quota", "delay", "reset", "refused")
MODES = (
    "direct",
    "weak-rule",
    "frozen",
    "unconditional",
    "selective",
    "blend",
    "no-client",
)


def dataset():
    rows = json.loads((ROOT / "manifest.json").read_bytes())
    if rows != list(plan()):
        raise ValueError("manifest drift")
    records = json.loads((ROOT / "observations.json").read_bytes())
    samples = []
    seen = set()
    for row, obs in zip(rows, records, strict=True):
        if len(obs) != 4 or obs[:2] != [row["batch"], row["slot"]]:
            raise ValueError("identity")
        values = [parse(json.dumps(item))[1:] for item in obs[2:]]
        key = hashlib.sha256(json.dumps(values).encode()).hexdigest()
        if key in seen:
            raise ValueError("duplicate")
        seen.add(key)
        parts = channels(np.asarray([values], float))
        parts.pop(row["mask"], None)
        samples.append(parts)
    y = np.array(
        [
            10
            if r["fault"] == "healthy"
            else r["target"] * 5 + TARGETS.index(r["fault"])
            for r in rows
        ]
    )
    return (
        samples,
        y,
        np.array([r["split"] for r in rows]),
        np.array([r["condition"] for r in rows]),
    )


def signals(p):
    # Undo historical softmax against its fixed healthy reference of one.
    return np.maximum(0, 1 + 0.5 * np.log(p[:10] / p[10]))


def assess(p, complete):
    x = np.sort(signals(p))
    if x[-2] >= 1 - 1e-9:
        return "contradictory"
    if not complete:
        return "incomplete"
    if x[-1] < 0.3 or (x[-1] >= 1.5 and x[-2] < 0.8):
        return "decisive"
    return "ambiguous"


def support(direct, index, complete):
    s = signals(direct)
    return bool(complete and max(s) < 0.5) if index == 10 else bool(s[index] >= 0.5)


def vector(parts, legacy=False):
    filled = dict(parts)
    for key, n in (("client", 5), ("file", 4), ("tcp", 6)):
        if key not in filled:
            filled[key] = np.ones((1, 2, 2, n))
    z = features(filled)[0]
    if legacy:
        return z
    mask = np.tile([int(k in parts) for k in ("file", "tcp")], (2, 1))
    return np.column_stack([z, mask])


class Frozen:
    def __init__(self):
        blob = gzip.decompress(
            Path("research/learn-04/parameters.json.gz").read_bytes()
        )
        if (
            hashlib.sha256(blob).hexdigest()
            != "41443a60d8acc62e458b5fa3408d99e812c7b1c0a620b98c0d84173b4c0ab99b"
        ):
            raise ValueError("frozen drift")
        self.w = json.loads(blob)["boost-full-45"]

    def predict_proba(self, z):
        rows = []
        for row in z.astype(np.float32):
            scores = np.log(self.w["priors"])
            for i, (left, right, feature, threshold, value) in enumerate(
                self.w["trees"]
            ):
                j = 0
                while left[j] != -1:
                    j = left[j] if float(row[feature[j]]) <= threshold[j] else right[j]
                scores[i % 5] += self.w["rate"] * value[j][0][0]
            rows.append(softmax(scores))
        return np.stack(rows)

    def score(self, parts):
        filled = dict(parts)
        for key, n in (("file", 4), ("tcp", 6)):
            if key not in filled:
                filled[key] = np.ones((1, 2, 2, n))
        return override(predict(self, filled), parts)[0]


def fit(kind, weight, samples, y, split, client=True):
    if not np.all(split == "train"):
        raise ValueError("training boundary")
    m = {
        "logit": LogisticRegression(C=0.5, max_iter=500, random_state=SEED),
        "forest": RandomForestClassifier(
            n_estimators=80, min_samples_leaf=2, n_jobs=1, random_state=SEED
        ),
        "boost": GradientBoostingClassifier(
            n_estimators=30, max_depth=2, learning_rate=0.08, random_state=SEED
        ),
    }[kind]
    data = []
    w = []
    for sample in samples:
        initial = {k: v for k, v in sample.items() if k != "client"}
        state = assess(evidence(initial)[0], len(initial) == 2)
        data.append(vector(sample if client else initial))
        w.extend([weight if state != "decisive" else 1] * 2)
    labels = np.where(np.arange(2) == y[:, None] // 5, y[:, None] % 5, 5)
    m.fit(np.vstack(data), labels.ravel(), sample_weight=np.array(w))
    if m.classes_.tolist() != list(range(6)):
        raise ValueError("class missing")
    return m


def learned(m, parts):
    p = np.maximum(1e-9, m.predict_proba(vector(parts)))
    out = np.r_[p[0, :5] * p[1, 5], p[1, :5] * p[0, 5], p[0, 5] * p[1, 5]]
    return out / out.sum()


def decide(mode, read, model):
    parts = {}
    for group in ("file", "tcp"):
        v = read(group)
        if v is not None:
            parts[group] = v
    p = evidence(parts)[0]
    state = assess(p, len(parts) == 2)
    invoke = mode in ("unconditional", "frozen") or (
        state != "decisive" and mode in ("selective", "blend", "no-client")
    )
    q = p
    if invoke:
        if mode != "no-client":
            parts["client"] = read("client")
        q = model.score(parts) if mode == "frozen" else learned(model, parts)
        if mode == "blend":
            q = 0.75 * q + 0.25 * p
    elif mode == "weak-rule" and state != "decisive":
        q = softmax(2 * np.r_[signals(p), 0.5])
    return (
        q,
        state,
        invoke,
        support(p, int(q.argmax()), "file" in parts and "tcp" in parts),
    )


def replay(db, mode, i, model):
    trace = []
    start = time.perf_counter_ns()

    def read(group):
        t = time.perf_counter_ns()
        item = db.execute(
            "SELECT payload FROM readings WHERE trial=? AND channel=?", (int(i), group)
        ).fetchone()
        value = np.array(json.loads(item[0]), float) if item else None
        trace.append([group, len(item[0]) if item else 0, time.perf_counter_ns() - t])
        return value

    q, state, invoke, supported = decide(mode, read, model)
    return q, state, invoke, supported, [trace, time.perf_counter_ns() - start]


def metrics(q, y, state, used, supported, cond, confidence):
    h = q.argmax(axis=1)
    hit = h == y
    result = {}
    for c in ("all", "hard", "weak", "missing", "overlap", "clean"):
        ix = (
            cond != "clean"
            if c == "hard"
            else (cond == c if c != "all" else np.ones(len(h), bool))
        )
        result[c] = [int(hit[ix].sum()), int(ix.sum())]
    matrix = np.zeros((6, 6), int)
    np.add.at(matrix, (classify(y), classify(h)), 1)
    gate = confidence >= 0.8
    bins = []
    for j in range(5):
        mask = np.minimum((confidence * 5).astype(int), 4) == j
        if mask.any():
            bins.append([int(mask.sum()), confidence[mask].mean(), hit[mask].mean()])
    risks = []
    for k in (len(h) // 4, len(h) // 2, len(h) * 3 // 4):
        cut = np.sort(confidence)[-k]
        risks.append(
            1
            - (
                hit[confidence > cut].sum()
                + hit[confidence == cut].mean() * (k - (confidence > cut).sum())
            )
            / k
        )
    result.update(
        matrix=matrix.tolist(),
        false_healthy=int(((h == 10) & (y != 10)).sum()),
        false_alarm=int(((h != 10) & (y == 10)).sum()),
        unsupported=int((~supported).sum()),
        unsupported_correct=int((hit & ~supported).sum()),
        invoked=int(used.sum()),
        state={
            s: [int(hit[state == s].sum()), int((state == s).sum())] for s in STATES
        },
        accepted=int(gate.sum()),
        wrong=int((gate & ~hit).sum()),
        accepted_unsupported=int((gate & ~supported).sum()),
        risk=risks,
        confidence=confidence.tolist(),
        brier=np.mean((confidence - hit) ** 2),
        raw_brier=np.mean((q.max(axis=1) - hit) ** 2),
        ece=sum(n * abs(p - a) for n, p, a in bins) / len(h),
        bins=bins,
    )
    return result


def paired(diff, condition):
    # Rows ordered by platform, then batches of three.
    rng = np.random.default_rng(SEED)
    picked = np.concatenate(
        [rng.integers(0, 24, (4000, 24)), rng.integers(24, 48, (4000, 24))], axis=1
    )
    out = {}
    for c in ("all", "hard", "clean"):
        ix = (
            condition != "clean"
            if c == "hard"
            else (condition == "clean" if c == "clean" else np.ones(len(diff), bool))
        )
        totals = (diff * ix).reshape(48, 3).sum(axis=1)
        counts = ix.reshape(48, 3).sum(axis=1)
        draws = totals[picked].sum(axis=1) / counts[picked].sum(axis=1)
        out[c] = [diff[ix].mean(), *np.quantile(draws, [0.025, 0.975])]
    return out


def run(samples, y, split, cond):
    start = time.process_time()
    tr, dev, cal, win, linux = [
        split == s for s in ("train", "dev", "cal", "windows", "kind")
    ]
    if list(map(np.sum, (tr, dev, cal, win, linux))) != [96, 48, 48, 72, 72]:
        raise ValueError("split")
    val = win | linux
    idx = np.flatnonzero(tr)
    result = {"curve": {}, "selection": {}, "training": {}, "arms": {}, "latency": {}}
    fitted = {}
    candidates = {}
    for kind in KINDS:
        for weight in (1, 3):
            label = f"{kind}-{weight}"
            curve = []
            for n in (48, 72, 96):
                sub = idx[:n]
                before = time.perf_counter()
                m = fit(kind, weight, [samples[i] for i in sub], y[sub], split[sub])
                result["training"][label + "-" + str(n)] = time.perf_counter() - before
                fitted[label + "-" + str(n)] = parameters(m)
                trainhit = np.mean(
                    [
                        decide("selective", samples[i].get, m)[0].argmax() == y[i]
                        for i in sub
                    ]
                )
                pred = np.stack(
                    [
                        decide("selective", samples[i].get, m)[0]
                        for i in np.flatnonzero(dev)
                    ]
                )
                curve.append(
                    [n, float(trainhit), (pred.argmax(axis=1) == y[dev]).mean()]
                )
            result["curve"][label] = curve
            result["selection"][label] = [
                curve[-1][2],
                np.mean(((pred - np.eye(11)[y[dev]]) ** 2).sum(axis=1)),
            ]
            candidates[label] = m
    name = max(
        candidates,
        key=lambda k: (result["selection"][k][0], -result["selection"][k][1]),
    )
    result["chosen"] = name
    kind, weight = name.split("-")
    reduced = fit(kind, int(weight), [samples[i] for i in idx], y[tr], split[tr], False)
    fitted["no-client"] = parameters(reduced)
    frozen = Frozen()
    timings = {k: [] for k in MODES}
    outputs = {k: [] for k in MODES}
    with tempfile.NamedTemporaryFile(
        dir="artifacts", suffix=".db", delete_on_close=False
    ) as tmp:
        path = Path(tmp.name).resolve()
        tmp.close()
        db = sqlite3.connect(path)
        try:
            db.execute(
                "CREATE TABLE readings(trial INTEGER,channel TEXT,payload TEXT,PRIMARY KEY(trial,channel))"
            )
            db.executemany(
                "INSERT INTO readings VALUES(?,?,?)",
                [
                    (i, k, json.dumps(v.tolist()))
                    for i, row in enumerate(samples)
                    for k, v in row.items()
                ],
            )
            db.commit()
        finally:
            db.close()
        db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
        try:
            db.execute("PRAGMA query_only=ON")
            rng = np.random.default_rng(SEED)
            for i in np.flatnonzero(cal | val):
                for mode in rng.permutation(MODES):
                    model = (
                        frozen
                        if mode == "frozen"
                        else reduced
                        if mode == "no-client"
                        else candidates[name]
                    )
                    p, state, invoke, supportflag, trace = replay(db, mode, i, model)
                    outputs[mode].append((p, state, invoke, supportflag))
                    if val[i]:
                        timings[mode].append(trace)
        finally:
            db.close()
    correct = {}
    for mode in MODES:
        scores, status, invocations, flags = zip(*outputs[mode])
        q = np.stack(scores)
        status = np.array(status)
        flags = np.array(flags)
        used = np.array(invocations)
        good = q[:48].argmax(axis=1) == y[cal]
        gap = -np.diff(np.sort(q, axis=1)[:, -2:][:, ::-1], axis=1)
        z = np.column_stack([gap, flags, *[status == s for s in STATES]])
        if len(set(good)) > 1:
            a = LogisticRegression(C=0.5).fit(z[:48], good)
            conf = a.predict_proba(z[48:])[:, 1]
            fitted["cal-" + mode] = parameters(a)
        else:
            conf = np.full(144, (good.sum() + 1) / 50)
            fitted["cal-" + mode] = {"constant": conf[0]}
        q = q[48:]
        out = {
            "cal_hits": int(good.sum()),
            "ranking": np.argsort(-q, axis=1, kind="stable").tolist(),
            "state": status[48:].tolist(),
            "supported": flags[48:].tolist(),
            "invoked": used[48:].tolist(),
        }
        for label, pick in (("pooled", val), ("windows", win), ("kind", linux)):
            ix = pick[val]
            out[label] = metrics(
                q[ix],
                y[pick],
                status[48:][ix],
                used[48:][ix],
                flags[48:][ix],
                cond[pick],
                conf[ix],
            )
        result["arms"][mode] = out
        correct[mode] = (q.argmax(axis=1) == y[val]).astype(int)
        traces = timings[mode]
        elapsed = [t / 1e6 for _, t in traces]
        calls = [c for a, _ in traces for c in a]
        result["latency"][mode] = {
            "calls": len(calls),
            "bytes": sum(c[1] for c in calls),
            "median_ms": np.median(elapsed),
            "mean_ms": np.mean(elapsed),
            "p95_ms": np.quantile(elapsed, 0.95),
            "query_ms": np.median([c[2] / 1e6 for c in calls]),
        }
    result["paired"] = {
        k: paired(correct["selective"] - h, cond[val]) for k, h in correct.items()
    }
    result["cpu"] = time.process_time() - start
    result["peak"] = getattr(psutil.Process().memory_info(), "peak_wset", None)
    return result, fitted, timings


if __name__ == "__main__":
    result, weights, times = run(*dataset())
    blob = json.dumps(
        weights, sort_keys=True, allow_nan=False, separators=(",", ":")
    ).encode()
    result["parameters_sha256"] = hashlib.sha256(blob).hexdigest()
    Path("artifacts/learn05-parameters.json.gz").write_bytes(
        gzip.compress(blob, mtime=0)
    )
    Path("artifacts/learn05-latency.json").write_text(json.dumps(times))
    print(json.dumps(result, indent=2, allow_nan=False))
