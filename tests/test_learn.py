import pytest

from scripts.p07a_learn import anomaly, calibrate, candidates, fit, paired, report


def test_no_name_or_injector_features():
    obs = {"cpu": (0.5, 1, 0.5, 0, 1), "inject_time": (99,) * 5}
    assert list(candidates({"x": obs}).values()) == list(
        candidates({"y": {"cpu": obs["cpu"]}}).values()
    )
    assert all(len(v) == 155 for v in candidates({"x": obs}).values())


def test_partition_guards():
    with pytest.raises(ValueError):
        fit([("dev", {}, ())], [], True, 0.1)
    with pytest.raises(ValueError):
        calibrate([("train", {}, ())], anomaly)


def test_reproduce_and_missing():
    x = candidates({"a": {"cpu": (1,) * 5}, "b": {}})
    train = [("train", x, ("a", "cpu"))]
    assert (
        fit(train, train, True, 0.01)[1]["weights"]
        == fit(train, train, True, 0.01)[1]["weights"]
    )
    summary, hits = report([("validation", x, ("unknown", "cpu"))], anomaly, (0, 0))
    assert hits == [0] and summary["recall"] == [0] * 4
    assert paired(train, [1], [0]) == [1] * 3
