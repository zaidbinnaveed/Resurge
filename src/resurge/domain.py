"""Pure incident transition policy. No model or storage access."""

from enum import StrEnum, auto


class State(StrEnum):
    DETECTED = auto()
    TRIAGED = auto()
    INVESTIGATING = auto()
    DIAGNOSED = auto()
    INSUFFICIENT_EVIDENCE = auto()
    ESCALATED = auto()
    PROPOSED = auto()
    PREFLIGHT = auto()
    REJECTED = auto()
    SANDBOX_TESTING = auto()
    AWAITING_APPROVAL = auto()
    EXPIRED = auto()
    DENIED = auto()
    AUTHORIZED = auto()
    REVALIDATING = auto()
    STALE = auto()
    EXECUTING = auto()
    VERIFYING = auto()
    EXECUTION_UNKNOWN = auto()
    FAILED = auto()
    RECOVERED = auto()
    ROLLBACK_PENDING = auto()
    ROLLED_BACK = auto()
    CANCELLING = auto()
    CANCELLED = auto()


S = State
_EDGES = {
    S.DETECTED: {S.TRIAGED},
    S.TRIAGED: {S.INVESTIGATING},
    S.INVESTIGATING: {S.DIAGNOSED, S.INSUFFICIENT_EVIDENCE},
    S.INSUFFICIENT_EVIDENCE: {S.ESCALATED},
    S.DIAGNOSED: {S.PROPOSED},
    S.PROPOSED: {S.PREFLIGHT},
    S.PREFLIGHT: {S.REJECTED, S.SANDBOX_TESTING},
    S.SANDBOX_TESTING: {S.REJECTED, S.AWAITING_APPROVAL},
    S.AWAITING_APPROVAL: {S.EXPIRED, S.DENIED, S.AUTHORIZED},
    S.AUTHORIZED: {S.REVALIDATING},
    S.REVALIDATING: {S.STALE, S.EXECUTING},
    S.EXECUTING: {S.VERIFYING, S.EXECUTION_UNKNOWN, S.FAILED},
    S.EXECUTION_UNKNOWN: {S.ESCALATED},
    S.VERIFYING: {S.RECOVERED, S.ROLLBACK_PENDING, S.ESCALATED},
    S.ROLLBACK_PENDING: {S.ROLLED_BACK, S.ESCALATED},
    S.CANCELLING: {S.CANCELLED, S.ESCALATED},
}
_REPLAY = {
    S.DETECTED,
    S.TRIAGED,
    S.INVESTIGATING,
    S.DIAGNOSED,
    S.INSUFFICIENT_EVIDENCE,
    S.ESCALATED,
    S.CANCELLING,
    S.CANCELLED,
}
_UNCERTAIN = {S.EXECUTING, S.EXECUTION_UNKNOWN, S.VERIFYING, S.ROLLBACK_PENDING}


def advance(
    current: State, target: State, *, replay: bool = True, reconciled: bool = False
) -> State:
    """Validate one edge. Operational edges are design contracts only in P01."""
    if not isinstance(current, State) or not isinstance(target, State):
        raise TypeError("unknown state")
    if replay and (current not in _REPLAY or target not in _REPLAY):
        raise ValueError("outside replay")
    if target is S.CANCELLING:
        if current not in _EDGES or current is S.CANCELLING:
            raise ValueError("cannot cancel")
        if replay and current is S.DIAGNOSED:
            raise ValueError("terminal diagnosis")
        if current in _UNCERTAIN and not reconciled:
            raise ValueError("reconcile pending effect")
    elif target not in _EDGES.get(current, set()):
        raise ValueError("invalid transition")
    return target
