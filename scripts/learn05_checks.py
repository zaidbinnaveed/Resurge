"""LEARN-05 offline invariants and frozen adapter checks."""

import json

import numpy as np
import pytest
from learn03 import parameters
from learn05 import (
    ROOT,
    TARGETS,
    Frozen,
    assess,
    channels,
    decide,
    evidence,
    fit,
    run,
    vector,
)
from learn05_lab import plan
from sklearn.ensemble import GradientBoostingClassifier


def test_strata_and_splits():
    rows = list(plan())
    assert rows == json.loads((ROOT / "manifest.json").read_bytes())
    assert len({(r["batch"], r["slot"]) for r in rows}) == 336
    assert len({(r["batch"], r["split"]) for r in rows}) == 112
    for s in ("windows", "kind"):
        subset = [r for r in rows if r["split"] == s]
        assert len(subset) == 72
        assert sum(r["condition"] != "clean" for r in subset) == 54
        assert not {r["style"] for r in subset} & {
            r["style"] for r in rows if r["split"] == "train"
        }


def test_decisive_short_circuit_and_boundaries():
    row = channels(np.ones((1, 2, 2, 15)))
    row["file"][:, :, :, 3] = 0
    row["tcp"][:, :, :, 2:5] = 0
    calls = []

    def read(key):
        calls.append(key)
        if key == "client":
            raise AssertionError("extra read")
        return row[key]

    p, status, called, ok = decide("selective", read, None)
    assert not called and ok and status == "decisive" and calls == ["file", "tcp"]
    assert np.argmax(p) == 10
    assert assess(p, False) == "incomplete"
    row["file"][0, 0, 1, 3] = 1
    assert decide("selective", read, None)[0].argmax() == 1
    row["tcp"][0, 1, 1, 3] = 1
    assert assess(evidence(row)[0], True) == "contradictory"
    with pytest.raises(ValueError):
        fit("boost", 1, [], None, np.array(["cal"]))


def test_no_leakage():
    raw = np.ones((1, 2, 2, 15))
    a = channels(raw)
    del a["file"]
    before = vector(a)
    raw[:, :, :, 5:9] = 100
    np.testing.assert_equal(before, vector(a))


def test_frozen_tree_replay():
    rng = np.random.default_rng(8)
    z = rng.normal(size=(80, 6))
    m = GradientBoostingClassifier(random_state=4, n_estimators=5).fit(
        z, np.arange(80) % 5
    )
    reader = Frozen()
    reader.w = parameters(m)
    np.testing.assert_allclose(reader.predict_proba(z), m.predict_proba(z), atol=1e-10)


def test_synthetic_cycle():
    rows = list(plan())
    x = np.random.default_rng(705).uniform(0.1, 1, (len(rows), 2, 2, 15))
    data = []
    for obs, r in zip(x, rows, strict=True):
        d = channels(obs[None])
        d.pop(r["mask"], None)
        data.append(d)
    y = np.array(
        [
            10
            if r["fault"] == "healthy"
            else 5 * r["target"] + TARGETS.index(r["fault"])
            for r in rows
        ]
    )
    d, w, t = run(
        data,
        y,
        np.array([r["split"] for r in rows]),
        np.array([r["condition"] for r in rows]),
    )
    assert (
        d["latency"]["selective"]["calls"]
        == 288 + d["arms"]["selective"]["pooled"]["invoked"]
    )
    assert d["latency"]["direct"]["calls"] == 288
    json.dumps([d, w, t], allow_nan=False)
