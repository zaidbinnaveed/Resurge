"""Synthetic log fragments exercise only the presentation boundary."""

import pytest

from scripts.demo import render

REV = "a" * 40


def fixture():
    yield "CLI replay passed elapsed_ms=100.0"
    yield "P08 serial_reads=100 median_ms=1.000 p95_ms=2.000 max_ms=3.000"
    yield REV + " Synced Healthy"
    yield "Forbidden as expected: GET /api/v1/namespaces/resurge-monitor/pods?limit=1 HTTP 403"
    yield "Forbidden as expected: POST /api/v1/namespaces/resurge-lab/configmaps HTTP 403"
    yield "P06 stage dry-run passed, cross-scope creates, direct writes and secrets denied"
    for i in range(1, 5):
        digest = str(i) * 64
        policy = "receipt-v1" if i < 4 else "reject-control-v1"
        result = "recovered" if i < 4 else "escalated"
        yield f"P06 trial {i} {policy}"
        yield "P04 probe healthy [[200,1],[200,1],[200,1],[200,1],[200,1]] alerts []"
        yield "observation healthy diagnosed evidence 1"
        yield "P04 probe unavailable [[503,1],[503,1],[503,1]] alerts [1, 2]"
        yield 'P05 grounded abstention {"abstain":"missing_mechanism","refs":["private-a","private-b"]}'
        yield "observation unavailable escalated evidence 0"
        yield f"P06 preauthorized {digest} private-proposal"
        yield "P06 admission rejected substituted revision"
        yield f"P06 verifying {i} {digest}"
        yield REV + " Synced Healthy"
        yield "P04 probe restored [[200,1],[200,1],[200,1],[200,1],[200,1]] alerts []"
        yield "observation restored diagnosed evidence 1"
        yield f"P06 verifier {digest} {result} functional True policy {policy}"
        yield f"P06 trial={i} detection_pipeline_ms=500 end_to_end_ms=1100"
    yield "P06 stop blocked redispatch after role revocation"


def test_sanitized_summary():
    report = render(fixture(), REV)
    assert "private" not in report and "1" * 64 not in report
    assert report.count("recovered") == 3 and report.count("escalated") == 1


@pytest.mark.parametrize(
    "old,new",
    [
        ("functional True", "functional False"),
        ("escalated functional", "recovered functional"),
        ("P06 verifying 1", "P06 verifying 2"),
        ("P06 stop blocked", "absent"),
        ("end_to_end_ms=1100", "end_to_end_ms=20"),
        ("private-a", "private-b"),
        ("HTTP 403", "HTTP 200"),
        ("[503,1]", "[200,1]"),
        (REV, "b" * 40),
    ],
)
def test_incomplete_or_inconsistent_evidence(old, new):
    with pytest.raises(ValueError):
        render((line.replace(old, new) for line in fixture()), REV)


def test_duplicate_run():
    with pytest.raises(ValueError):
        render([*fixture(), *fixture()], REV)
