"""Isolated model checks, run with the research wheels on PYTHONPATH."""

import numpy as np
import pytest
from learn02 import fit, hybrid, joint, summary
from learn02_data import convert, features, partition


def test_gauge_counter_reset():
    x = np.tile(np.arange(60, dtype=float), (1, 5, 1))
    x[:, :, 20:] -= 20
    y = convert(x, "auto")
    assert np.isnan(y[0, 0, 20]) and y[0, 0, 21] == 0.1
    np.testing.assert_equal(y[:, 1:3], x[:, 1:3])
    np.testing.assert_equal(convert(x, "raw"), x)


def test_missing():
    x = np.zeros((2, 5, 60))
    x[1, 3] = np.nan
    v = features(x)
    assert np.isfinite(v).all() and v[1, 36] == 1 and v[0, 36] == 0


def test_boundaries():
    assert partition("TT", "any") == "validation"
    with pytest.raises(ValueError):
        fit("logit", [({"split": "cal"}, None, 0, 1)])
    v = np.array([[0.8, 0.3, 0.2, 0.2, 0.2, 0.1], [0.2, 0, 0, 0, 0, 1]])
    assert np.argmax(joint(v)) == 0
    assert np.argmax(hybrid(v, np.arange(10).reshape(2, 5))) == 9


def test_tied_risk():
    rows = np.array([(1, 1, 1 if i < 50 else 2, 0, 0, 0) for i in range(125)])
    np.testing.assert_allclose(summary(rows, rows)["risks"], [0.6] * 3)
