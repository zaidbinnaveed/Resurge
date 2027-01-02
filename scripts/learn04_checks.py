"""Isolated LEARN-04 regression and edge checks. No hosted access."""

import json
import sqlite3
import tempfile
from pathlib import Path

import numpy as np
import pytest
from learn04 import (
    ROOT,
    channels,
    features,
    override,
    replay,
    report,
    run,
    train,
    write_store,
)
from learn04_lab import parse, plan


def test_split_ownership():
    r = list(plan())
    assert r == json.loads((ROOT / "manifest.json").read_bytes())
    assert len({(v["batch"], v["slot"]) for v in r}) == 120
    assert len({(v["load"], v["limit"]) for v in r}) == 40
    assert all((v["style"] == "fanout") == (v["split"] == "validation") for v in r)
    assert all(
        v["split"] in ("cal", "validation") for v in r if v["fault"] == "refused"
    )
    assert (
        len(
            {
                (i, w)
                for i in range(40)
                for w in {v["split"] for v in r if v["batch"] == i}
            }
        )
        == 40
    )


def test_boundaries():
    with pytest.raises(ValueError):
        train("boost", {}, np.array([4]), np.array(["train"]))
    with pytest.raises(ValueError):
        train("boost", {}, np.array([0]), np.array(["dev"]))
    with pytest.raises(ValueError):
        parse(json.dumps([1, [0] * 15, ["target"] * 15]))
    x = np.ones((2, 2, 2, 15))
    a = features({"client": channels(x)["client"]})
    x[:, :, :, 5:] = 20
    np.testing.assert_equal(a, features({"client": channels(x)["client"]}))
    p = np.full((2, 11), 1 / 11)
    np.testing.assert_equal(p, override(p, {"client": channels(x)["client"]}))


def test_read_only():
    with tempfile.NamedTemporaryFile(dir="artifacts", delete_on_close=False) as f:
        f.close()
        check_store(Path(f.name).resolve())


def check_store(path):
    write_store(path, np.ones((2, 2, 2, 15)))
    db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
    try:
        with pytest.raises(sqlite3.OperationalError):
            db.execute("DELETE FROM telemetry")
        p, trace = replay(db, {}, [], "direct", 1, 0)
        assert len(trace[0]) == 2 and p.shape == (11,)
        assert [v[1] for v in db.execute("PRAGMA table_info(telemetry)")] == [
            "trial",
            "channel",
            "payload",
        ]
    finally:
        db.close()


def test_tied_risk():
    p = np.tile(np.eye(11)[0], (62, 1))
    y = np.arange(62) % 2
    a, _ = report(p, y, np.array(["dev"] * 2 + ["cal"] * 30 + ["validation"] * 30))
    np.testing.assert_allclose(a["risk"], [0.5] * 3)


def test_synthetic_cycle():
    rows = list(plan())
    split = np.array([r["split"] for r in rows])
    y = np.array([10 if i % 5 == 4 else (i % 5) + 5 * (i % 2) for i in range(120)])
    raw = np.random.default_rng(10).uniform(0.1, 4, (120, 2, 2, 15))
    d, w, t = run(raw, y, split)
    assert len(t["entropy"]) == 30 and w["action_tables"]
    assert d["latency"]["full"]["count"] == 90
    assert d["latency"]["entropy"]["count"] == 60
    for v in d["arms"].values():
        assert sum(v["hits"]) == round(v["jra"] * 30)
    json.dumps([d, w, t], allow_nan=False)
