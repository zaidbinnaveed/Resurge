"""Run separately in the isolated LEARN-02 wheel environment."""

import json

import numpy as np
import pytest
from learn03 import acquire, design, fit, inputs, run, strict, transform
from learn03_lab import FAULTS, parse, plan


def test_groups():
    rows = list(plan())
    assert len({r["seed"] for r in rows}) == 96
    for i in range(24):
        group = rows[4 * i : 4 * i + 4]
        assert len({r["split"] for r in group}) == 1
        assert {r["fault"] for r in group} == set(FAULTS)
    assert len({(r["limit"], r["load"]) for r in rows}) == 24


def test_no_configuration_or_future_channels():
    raw = np.ones((3, 2, 2, 14))
    before = inputs(transform(raw), [0, 2])
    raw[:, :, :, 4:7] = 800
    raw[:, :, :, 10:] = 500
    np.testing.assert_equal(inputs(transform(raw), [0, 2]), before)
    with pytest.raises(ValueError):
        fit("forest", None, None, np.array(["validation"]))
    with pytest.raises(ValueError):
        parse(json.dumps([0, [1] * 14, [float("nan")] * 14]))
    with pytest.raises(ValueError):
        parse(json.dumps([0, [1] * 14, ["label"] * 14]))


def test_hypotheses():
    scores = np.array([[0.31, 0, 0, 0, 0.2, 0.2, 0.2, 0.09]])
    assert scores.argmax() == 0 and strict(scores).argmax() == 4
    assert design(np.ones((1, 2, 3))).shape == (1, 8, 12)
    choice, gain = acquire(scores, np.zeros((16, 2, 17)), np.arange(16) % 8)
    assert gain[0] >= -1e-10 and 1 <= choice[0] <= 3


def test_synthetic_integration():
    rng = np.random.default_rng(19)
    raw = rng.uniform(0.1, 10, (96, 2, 2, 14))
    rows = list(plan())
    scores = run(
        raw,
        np.array([r["target"] * 4 + FAULTS.index(r["fault"]) for r in rows]),
        np.array([r["split"] for r in rows]),
    )
    assert sum(scores["actions"]) == 24
    for arm in scores["arms"].values():
        assert arm["recall"] == sorted(arm["recall"])
        assert np.sum(arm["matrix"]) == 24
    json.dumps(scores, allow_nan=False)
