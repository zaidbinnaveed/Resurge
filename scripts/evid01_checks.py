"""Contract cases only. Never use validation labels as fixtures."""

from dataclasses import replace

import pytest
from evid01 import MODES, historical, views
from evid01_lab import plan
from evid01_policy import GROUPS, SCHEMA, State, record, resolve


def fixture(**overrides):
    rows = []
    for i in (0, 1):
        for k, schema in SCHEMA.items():
            value = int(schema[2] == "bool")
            rows.append(
                record(i, k, overrides.get(k, value) if not i else value, 50, "a" * 64)
            )
    return rows


def decide(rows, mode="bedi"):
    return resolve(lambda g: [e for e in rows if e.kind in GROUPS[g]], 55, mode)


def test_boundaries():
    assert decide(fixture())["state"] == State.HEALTHY
    for k in ("live", "ready", "correct", "speed", "peer", "wait"):
        assert decide(fixture(**{k: None}))["state"] == State.UNKNOWN
    assert decide([])["state"] == State.UNKNOWN
    assert decide(fixture(correct=0, repeat=0))["state"] == State.FAULTY
    assert decide(fixture(correct=0, repeat=0))["answer"] is None
    assert decide(fixture(correct=0, repeat=1, client=8))["state"] == State.UNKNOWN


@pytest.mark.parametrize(
    "change",
    [
        {"namespace": "other"},
        {"entity": 42},
        {"until": 54},
        {"at": 56},
        {"value": float("nan")},
        {"value": "1"},
        {"source": "fake"},
        {"available": False},
        {"provenance": None},
        {"unit": "ms"},
    ],
)
def test_invalid(change):
    rows = [replace(e, **change) if e.kind == "live" else e for e in fixture()]
    assert decide(rows)["state"] == State.UNKNOWN


def test_timeout_and_competition():
    timeout = fixture(
        client=12, correct=0, repeat=0, peer=0, listen=None, latency=400, speed=400
    )
    assert decide(timeout)["answer"] is None
    assert decide(fixture(client=12, correct=0, repeat=0, peer=0, listen=0))[
        "answer"
    ] == (0, "refused")
    assert (
        decide(fixture(client=12, correct=0, repeat=0, peer=0, listen=0, reject=3))[
            "answer"
        ]
        is None
    )
    assert (
        decide(fixture(client=12, correct=0, repeat=0, peer=0, listen=0, route=None))[
            "answer"
        ]
        is None
    )
    assert (
        decide(
            fixture(client=12, correct=0, repeat=0, peer=0, listen=0, wire=12, route=0)
        )["answer"]
        is None
    )


def test_budget_duplication_and_interrupt():
    rows = fixture()
    assert decide(rows + rows) == decide(rows)
    rows.append(record(0, "live", 0, 50, "b" * 64))
    assert decide(rows)["state"] == State.UNKNOWN
    for error in (InterruptedError, TimeoutError, PermissionError):

        def read(group, exc=error):
            assert group in GROUPS
            raise exc

        out = resolve(read, 55)
        assert out["state"] == State.UNKNOWN and len(out["calls"]) <= 6
    assert resolve(lambda g: iter([None] * 100), 55)["state"] == State.UNKNOWN


def test_temporal():
    rows = fixture(client=12, correct=0, repeat=0, peer=0, listen=0)
    assert (
        decide([replace(e, at=54) if e.kind == "listen" else e for e in rows])["answer"]
        is None
    )


def test_match_and_separation():
    rows = [r for j in range(6) for r in plan(j)]
    assert len(rows) == len({r["nonce"] for r in rows}) == 132
    a = {"values": dict.fromkeys(SCHEMA, 0), "times": dict.fromkeys(SCHEMA, 0)}
    assert views([a, a]) == views([dict(a, truth="secret", follow=[1]), a])
    v = [1, 2, 3, 0, None, 98304, None, None, 0, 1, 2, 0, 0, 0, 12]
    for mask in ("", "tcp", "file"):
        out = historical([[0, v, v, 1]] * 2, mask)
        assert set(out) == {"frozen", "direct", "weak-rule", "rule"}
    for mode in MODES:
        out = decide(fixture(), mode)
        assert len(set(out["calls"])) == len(out["calls"]) <= 6
        assert not {"approve", "execute", "remediate"} & out.keys()
