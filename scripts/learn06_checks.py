import numpy as np
from learn06 import observe, plan, risk


def fixture():
    v = [1, 2, 3, 0, 0, 98304, 1, 1, 0, 1, 2, 0, 0, 0, 12]
    return [[1, v.copy(), v.copy(), 1] for _ in range(2)]


def test_timeout_has_no_refusal_support():
    pair = fixture()
    pair[0][2][13] = pair[0][2][3] = 12
    for windows in (True, False):
        p, rows, healthy, reads, _ = observe(pair, "clean", windows)
        assert not healthy and reads == [[0, 1]] and rows[0][9] == 0
        assert p["rule"].argmax() != 4
    pair[0][3] = 0
    assert observe(pair, "clean", True)[0]["rule"].argmax() == 4


def test_mask_and_health():
    pair = fixture()
    assert observe(pair, "clean", True)[2]
    for mask, j in (("file", 8), ("tcp", 12)):
        pair = fixture()
        before = observe(pair, mask, False)
        pair[1][2][j] = 8
        after = observe(pair, mask, False)
        assert not after[2]
        np.testing.assert_equal(before[1], after[1])
        np.testing.assert_equal(before[0]["rule"], after[0]["rule"])


def test_competition():
    pair = fixture()
    pair[0][2][5] *= 2
    pair[1][2][8] = pair[1][2][3] = 5
    result = observe(pair, "overlap", True)
    assert result[-1] and result[0]["rule"].argmax() == 6


def test_groups_and_ties():
    assert len({r["seed"] for r in plan()}) == 144
    assert risk(np.ones(4), np.array([1, 0, 0, 1]), 1) == 0.5
