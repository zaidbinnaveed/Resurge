from itertools import pairwise, product

import pytest

from resurge.domain import State, advance

# Independent specification paths. Every pair outside the union must fail.
PATHS = """
DETECTED TRIAGED INVESTIGATING DIAGNOSED PROPOSED PREFLIGHT SANDBOX_TESTING
INVESTIGATING INSUFFICIENT_EVIDENCE ESCALATED
PREFLIGHT REJECTED
SANDBOX_TESTING REJECTED
SANDBOX_TESTING AWAITING_APPROVAL AUTHORIZED REVALIDATING EXECUTING VERIFYING RECOVERED
AWAITING_APPROVAL DENIED
AWAITING_APPROVAL EXPIRED
REVALIDATING STALE
EXECUTING FAILED
EXECUTING EXECUTION_UNKNOWN ESCALATED
VERIFYING ESCALATED
VERIFYING ROLLBACK_PENDING ROLLED_BACK
ROLLBACK_PENDING ESCALATED
CANCELLING CANCELLED
CANCELLING ESCALATED
"""
EDGES = set()
for path in PATHS.strip().splitlines():
    names = path.split()
    EDGES.update(pairwise(names))

REPLAY = {
    "DETECTED",
    "TRIAGED",
    "INVESTIGATING",
    "DIAGNOSED",
    "INSUFFICIENT_EVIDENCE",
    "ESCALATED",
    "CANCELLING",
    "CANCELLED",
}


@pytest.mark.parametrize("replay,reconciled", list(product([True, False], repeat=2)))
def test_transition_matrix(replay: bool, reconciled: bool) -> None:
    for source, destination in product(State, repeat=2):
        a, b = source.name, destination.name
        allowed = (a, b) in EDGES
        if b == "CANCELLING":
            allowed = a in {edge[0] for edge in EDGES} and a != "CANCELLING"
            if a in {"EXECUTING", "EXECUTION_UNKNOWN", "VERIFYING", "ROLLBACK_PENDING"}:
                allowed = reconciled
            if replay and a == "DIAGNOSED":
                allowed = False
        if replay and not {a, b} <= REPLAY:
            allowed = False
        if allowed:
            assert (
                advance(source, destination, replay=replay, reconciled=reconciled)
                is destination
            )
        else:
            with pytest.raises(ValueError):
                advance(source, destination, replay=replay, reconciled=reconciled)


def test_raw_string_rejected() -> None:
    with pytest.raises(TypeError):
        advance("detected", State.TRIAGED)  # type: ignore[arg-type]
