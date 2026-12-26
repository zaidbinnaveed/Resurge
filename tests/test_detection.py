import hashlib
import time

import pytest

from resurge.detection import Stream, load
from scripts.evaluate_detection import dataset, reference, report


def test_split_and_reproduction():
    rows = list(dataset())
    assert rows == list(dataset())
    assert len({r[1] for r in rows}) == 90
    assert len({(r[0], r[1]) for r in rows}) == 90
    assert not any(r[5] for r in rows[:600])
    model = reference(rows)
    assert model == reference(rows[:600])
    raw = model.dump()
    digest = hashlib.sha256(raw).hexdigest()
    assert digest == "9ed26b78df3cad58a1816239285c5ed72a427b89a3073c2e2bb745c35d05b26c"
    assert load(raw, digest) == model
    with pytest.raises(ValueError):
        load(raw + b"x", digest)
    for blob in (b'["bad",[],[],0]', b"x" * 65537):
        with pytest.raises(ValueError):
            load(blob, hashlib.sha256(blob).hexdigest())
    scores = report(rows, model)
    assert [scores[k]["tp"] for k in ("fixed", "slo", "knn")] == [90, 200, 297]
    assert report(rows, load(raw, digest)) == scores


def test_suppression():
    stream = Stream(reference(list(dataset())))
    end = time.monotonic() + 5
    fault = (1.0, 10.0, 0.0)
    for i, (x, age, deadline) in enumerate(
        [
            (None, 0, end),
            (fault, 31, end),
            (fault, -1, end),
            (fault, 0, 0),
            ((0.0, float("nan"), 0.0), 0, end),
            ((0.0, 70000.0, 1.0), 0, end),
        ]
    ):
        assert not stream.alert(i * 2, fault, 0, end)
        assert not stream.alert(i * 2 + 1, x, age, deadline)
    assert not stream.alert(12, fault, 0, end)
    assert not stream.alert(12, fault, 0, end)
    assert not stream.alert(14, fault, 0, end)
    assert stream.alert(15, fault, 0, end)
    assert not stream.alert(16, (0.0, 50.0, 0.0), 0, end)
