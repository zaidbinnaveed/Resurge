"""Offline LEARN-03 ranking, calibration and fixed-budget read replay."""

import os

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import gzip
import hashlib
import json
import time
from pathlib import Path

import numpy as np
import psutil
from learn03_lab import FAULTS, parse, plan
from scipy.special import softmax
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression

ROOT = Path("research/learn-03")
SEED = 703
KINDS = ("logit", "forest", "boost", "pair")
# client, CPU, storage, UDP
GROUPS = (slice(0, 4), slice(4, 9), slice(9, 13), slice(13, 17))


def data():
    raw = json.loads((ROOT / "observations.json").read_bytes())
    records = list(plan())
    if len(raw) != len(records):
        raise ValueError("incomplete")
    seen = set()
    samples = []
    for obs, r in zip(raw, records, strict=True):
        if obs[:2] != [r["batch"], r["slot"]] or len(obs) != 4:
            raise ValueError("identity")
        pair = [parse(json.dumps(v))[1:] for v in obs[2:]]
        digest = hashlib.sha256(json.dumps(pair).encode()).hexdigest()
        if digest in seen:
            raise ValueError("duplicate")
        seen.add(digest)
        samples.append(pair)
    return (
        np.array(samples, float),
        np.array([4 * r["target"] + FAULTS.index(r["fault"]) for r in records]),
        np.array([r["split"] for r in records]),
    )


def transform(x):
    # All features are channel-local. No configuration, service ID, ordering, clock or labels.
    before, after = x[:, :, 0, :], x[:, :, 1, :]
    floors = np.array(
        [0.01, 0.1, 0.1, 1, 1000, 1000, 1, 16384, 0.05, 0.05, 0.1, 0.1, 1, 1]
    )

    def ratio(a, b, f):
        return np.where(
            (a < 0) | (b < 0),
            0,
            np.log((np.maximum(a, 0) + f) / (np.maximum(b, 0) + f)),
        )

    d = ratio(after, before, floors)

    def rate(k):
        return ratio(
            after[:, :, k] / after[:, :, 0],
            before[:, :, k] / before[:, :, 0],
            floors[k],
        )

    return np.concatenate(
        [
            d[:, :, :4],
            d[:, :, 4:7],
            rate(4)[:, :, None],
            (after[:, :, 5:6] < 0).astype(float),
            d[:, :, 7:10],
            rate(7)[:, :, None],
            d[:, :, 10:],
        ],
        axis=2,
    )


def inputs(x, groups):
    z = np.concatenate([x[:, :, GROUPS[g]] for g in groups], axis=2)
    return np.concatenate((z, z - z[:, ::-1]), axis=2)


def design(z):
    # One-hot mechanism interactions for pairwise utility.
    return (z[:, :, None, None, :] * np.eye(4)[None, None, :, :, None]).reshape(
        len(z), 8, -1
    )


def fit(kind, z, y, split):
    if not np.all(split == "train"):
        raise ValueError("training boundary")
    if kind == "pair":
        v = design(z)
        delta = v[np.arange(len(y)), y, None] - v
        delta = delta[np.arange(8) != y[:, None]]
        return LogisticRegression(C=0.3, random_state=SEED, max_iter=500).fit(
            np.vstack([delta, -delta]), np.repeat([1, 0], len(delta))
        )
    m = {
        "logit": LogisticRegression(max_iter=500, C=0.5, random_state=SEED),
        "forest": RandomForestClassifier(
            n_estimators=96, min_samples_leaf=2, n_jobs=1, random_state=SEED
        ),
        "boost": GradientBoostingClassifier(
            n_estimators=32, max_depth=2, learning_rate=0.08, random_state=SEED
        ),
    }[kind]
    labels = np.where(np.arange(2) == y[:, None] // 4, y[:, None] % 4, 4)
    return m.fit(z.reshape(len(z) * 2, -1), labels.ravel())


def predict(kind, m, z):
    if kind == "pair":
        return softmax(design(z) @ m.coef_[0], axis=1)
    score = (
        m.predict_proba(z.reshape(len(z) * 2, -1))
        .reshape(-1, 2, 5)[:, :, :4]
        .reshape(-1, 8)
    )
    return score / np.maximum(score.sum(axis=1, keepdims=True), 1e-10)


def strict(p):
    q = p.reshape(-1, 2, 4)
    return (
        q + (q.sum(axis=2).argmax(axis=1)[:, None] == np.arange(2))[:, :, None]
    ).reshape(-1, 8)


def direct(x):
    # Mechanism probes: consumption, bytes written, median RTT, missed replies.
    return x[:, :, [4, 9, 13, 15]].reshape(-1, 8)


def outcomes(x, g):
    index = {1: [4], 2: [9], 3: [13, 15]}[g]
    a = x[:, :, index].reshape(len(x), -1)
    return np.where(a.max(axis=1) > 0.35, a.argmax(axis=1) + 1, 0)


def entropy(p):
    return -(p * np.log(np.maximum(p, 1e-12))).sum(axis=-1)


def acquire(prior, xtrain, ytrain):
    # Empirical channel likelihood with symmetric smoothing. No test outcomes.
    gains = []
    for g, n in ((1, 3), (2, 3), (3, 5)):
        counts = np.full((8, n), 0.5)
        np.add.at(counts, (ytrain, outcomes(xtrain, g)), 1)
        likelihood = counts / counts.sum(axis=1, keepdims=True)
        gains.append(entropy(prior @ likelihood) - prior @ entropy(likelihood))
    gains = np.stack(gains, axis=1)
    return gains.argmax(axis=1) + 1, gains.max(axis=1)


def evaluate(s, y, cal, val):
    rank = np.argsort(-s, axis=1, kind="stable")
    top = rank[:, 0]
    second = rank[:, 1]
    gap = s[np.arange(len(y)), top] - s[np.arange(len(y)), second]
    good = top == y
    if np.any(cal & val):
        raise ValueError("calibration overlap")
    if np.unique(good[cal]).size == 1:
        p = np.full(val.sum(), (good[cal].sum() + 1) / (cal.sum() + 2))
    else:
        m = LogisticRegression(C=1, random_state=SEED).fit(gap[cal, None], good[cal])
        p = m.predict_proba(gap[val, None])[:, 1]
    calibration = parameters(m) if np.unique(good[cal]).size > 1 else {"constant": p[0]}
    yy, tt, h = y[val], top[val], good[val]
    confusion = np.zeros((4, 4), int)
    np.add.at(confusion, (yy % 4, tt % 4), 1)
    risk = []
    for k in (6, 12, 18):
        cut = np.sort(p)[-k]
        risk.append(
            1 - (h[p > cut].sum() + h[p == cut].mean() * (k - (p > cut).sum())) / k
        )
    bins = []
    for i in range(5):
        idx = np.minimum((5 * p).astype(int), 4) == i
        if idx.any():
            bins.append([int(idx.sum()), p[idx].mean(), h[idx].mean()])
    return {
        "calibration": calibration,
        "confidence": p.tolist(),
        "ranking": rank[val].tolist(),
        "jra": h.mean(),
        "component": (tt // 4 == yy // 4).mean(),
        "mechanism": (tt % 4 == yy % 4).mean(),
        "by_fault": [int(h[yy % 4 == j].sum()) for j in range(4)],
        "recall": [
            np.any(rank[val, :k] == yy[:, None], axis=1).mean() for k in (1, 3, 5)
        ],
        "matrix": confusion.tolist(),
        "risk": risk,
        "brier": np.mean((h - p) ** 2),
        "ece": sum(n * abs(a - b) for n, a, b in bins) / len(h),
        "bins": bins,
        "accepted": int((p >= 0.8).sum()),
        "errors": int(((p >= 0.8) & ~h).sum()),
    }, h.astype(int)


def parameters(m):
    result = {"classes": m.classes_.tolist(), "type": type(m).__name__}
    if hasattr(m, "coef_"):
        result.update(coef=m.coef_.tolist(), bias=m.intercept_.tolist())
    else:
        if hasattr(m, "learning_rate"):
            result.update(rate=m.learning_rate, priors=m.init_.class_prior_.tolist())
        result["trees"] = []
        for estimator in np.asarray(m.estimators_, dtype=object).ravel():
            t = estimator.tree_
            result["trees"].append(
                [
                    a.tolist()
                    for a in (
                        t.children_left,
                        t.children_right,
                        t.feature,
                        t.threshold,
                        t.value,
                    )
                ]
            )
    return result


def run(raw, y, split, fitted=None):
    if fitted is None:
        fitted = {}
    start = time.process_time()
    train, dev, cal, val = [split == k for k in ("train", "dev", "cal", "validation")]
    if [int(v.sum()) for v in (train, dev, cal, val)] != [40, 16, 16, 24]:
        raise ValueError("split size")
    x = transform(raw)
    results = {"curves": {}, "arms": {}, "times": {}}
    scores = {}

    def learn(kind, groups, n, label):
        z = inputs(x, groups)
        idx = np.flatnonzero(train)[:n]
        t = time.process_time()
        m = fit(kind, z[idx], y[idx], split[idx])
        elapsed = time.process_time() - t
        t = time.perf_counter()
        pred = predict(kind, m, z)
        results["times"][label] = [elapsed, (time.perf_counter() - t) * 1000 / len(x)]
        fitted[label] = parameters(m)
        return pred

    for kind in KINDS:
        curve = []
        for n in (16, 28, 40):
            pred = learn(kind, [0, 1, 2, 3], n, kind + str(n))
            hit = pred.argmax(axis=1) == y
            curve.append([n, hit[np.flatnonzero(train)[:n]].mean(), hit[dev].mean()])
        scores[kind] = pred
        results["curves"][kind] = curve
    chosen = max(KINDS, key=lambda k: results["curves"][k][-1][-1])
    results["chosen"] = chosen
    full = scores[chosen]
    scores["strict"] = strict(full)
    # Refit the historical two-head algorithms on the same feature matrix.
    from learn02 import fit as stage_fit
    from learn02 import joint
    from learn02 import predict as stage_predict

    for label, groups in (("stage", [0, 1, 2, 3]), ("stage-client", [0])):
        z = inputs(x, groups)
        rows = [
            ({"split": part}, v, int(k // 4), int(k % 4))
            for part, v, k in zip(split, z, y, strict=True)
        ]
        for algorithm in ("logit", "forest"):
            t = time.process_time()
            heads = stage_fit(algorithm, [r for r in rows if r[0]["split"] == "train"])
            cost = time.process_time() - t
            t = time.perf_counter()
            name = algorithm + "-" + label
            scores[name] = np.stack(
                [joint(s).ravel() for s in stage_predict(heads, rows)]
            )
            results["times"][name] = [cost, (time.perf_counter() - t) * 1000 / len(x)]
            fitted[name] = [parameters(h) for h in heads]
    for kind in KINDS:
        scores[kind + "-client"] = learn(kind, [0], 40, kind + "-client")
    client = scores[chosen + "-client"]
    for g in (1, 2, 3):
        scores[f"add{g}"] = learn(chosen, [0, g], 40, f"add{g}")
        scores[f"drop{g}"] = learn(
            chosen, [i for i in range(4) if i != g], 40, f"drop{g}"
        )
    evidence = direct(x)
    scores["direct"] = evidence
    # Contradiction: a different probe rises strongly while this one is flat.
    contradiction = (evidence < 0.1) & (evidence.max(axis=1, keepdims=True) > 0.7)
    scores["hybrid"] = softmax(
        np.log(client + 1e-8) + evidence - contradiction.astype(float), axis=1
    )
    action, gain = acquire(client, x[train], y[train])
    results["policy_trace"] = action[val].tolist()
    results["actions"] = np.bincount(action[val], minlength=4).tolist()
    results["expected_nats"] = gain[val].mean()
    for name, choices in (
        ("entropy", action),
        ("random", np.random.default_rng(SEED).integers(1, 4, len(x))),
    ):
        scores[name] = np.stack([scores[f"add{g}"][i] for i, g in enumerate(choices)])
    results["observability"] = {}
    for mask, label in ((train, "train"), (val, "validation")):
        stats = []
        for j in range(4):
            pick = np.flatnonzero(mask & (y % 4 == j))
            signal = x[pick, y[pick] // 4]
            stats.append(np.median(signal, axis=0).tolist())
        results["observability"][label] = stats
    results["throttle_trials"] = int((raw[np.arange(len(y)), y // 4, 1, 6] > 0).sum())
    results["throttle_missing"] = int((raw[:, :, :, 6] < 0).sum())
    results["cpu_throttle_trials"] = int(
        ((raw[np.arange(len(y)), y // 4, 1, 6] > 0) & (y % 4 == 0)).sum()
    )
    hits = {}
    for name, s in scores.items():
        summary, h = evaluate(s, y, cal, val)
        summary["reads"] = (
            1
            if name.endswith("-client")
            else 2
            if name.startswith("add") or name in ("entropy", "random")
            else 3
            if name.startswith("drop") or name == "direct"
            else 4
        )
        summary["dev"] = np.mean(s[dev].argmax(axis=1) == y[dev])
        summary["cal"] = np.mean(s[cal].argmax(axis=1) == y[cal])
        results["arms"][name] = summary
        hits[name] = h
    results["paired"] = {}
    indices = np.random.default_rng(SEED).integers(0, 6, (4000, 6))
    for key, h in hits.items():
        diff = (hits[chosen] - h).reshape(6, 4).mean(axis=1)
        results["paired"][key] = [
            diff.mean(),
            *np.quantile(diff[indices].mean(axis=1), [0.025, 0.975]),
        ]
    results["cpu_s"] = time.process_time() - start
    results["peak_bytes"] = getattr(psutil.Process().memory_info(), "peak_wset", None)
    return results


if __name__ == "__main__":
    fitted = {}
    result = run(*data(), fitted=fitted)
    blob = json.dumps(
        fitted, allow_nan=False, sort_keys=True, separators=(",", ":")
    ).encode()
    result["parameters_sha256"] = hashlib.sha256(blob).hexdigest()
    Path("artifacts/learn03-parameters.json.gz").write_bytes(
        gzip.compress(blob, mtime=0)
    )
    print(json.dumps(result, indent=2, allow_nan=False))
