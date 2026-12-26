"""Single-target disposable lab broker. No HTTP, diagnosis or shell interface."""

import hashlib
import hmac
import json
import sqlite3
import time
from collections.abc import Callable, Iterator
from contextlib import closing, contextmanager
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Denied(Exception):
    pass


class Proposal(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)
    scenario: Literal["payment-selector-drift-v1"]
    cluster: str = Field(pattern=r"^resurge-[0-9a-f]{12}$")
    scope: Literal["resurge-lab"]
    target: Literal["Service/payment"]
    action: Literal["sync-pinned-payment"]
    actor: Literal["lab-operator"]
    executor: Literal["lab-sync"]
    verifier: Literal["receipt-v1", "reject-control-v1"]
    revision: str = Field(pattern=r"^[a-f0-9]{40}$")
    uid: str = Field(pattern=r"^[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}$")
    app_uid: str = Field(pattern=r"^[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}$")
    version: str = Field(pattern=r"^[1-9][0-9]{0,19}$")
    evidence: str = Field(pattern=r"^[0-9a-f]{64}$")
    issued: int
    expires: int

    @property
    def digest(self) -> str:
        raw = json.dumps(self.model_dump(), sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(raw.encode()).hexdigest()


def sign(p: Proposal, key: bytes) -> str:
    if len(key) != 32:
        raise Denied("key")
    return hmac.digest(key, p.digest.encode(), "sha256").hex()


class Journal:
    """One private database per disposable cluster, never shared with the agent."""

    def __init__(self, path: Path):
        self.path = path
        with self.tx() as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS runs(fence INTEGER PRIMARY KEY, digest TEXT UNIQUE,state TEXT,changed REAL)"
            )
            db.execute(
                "CREATE TABLE IF NOT EXISTS events(fence INTEGER,state TEXT,at REAL)"
            )
            db.execute("CREATE TABLE IF NOT EXISTS stopped(flag INTEGER)")

    @contextmanager
    def tx(self) -> Iterator[sqlite3.Connection]:
        with closing(sqlite3.connect(self.path, timeout=3)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            yield db

    def stop(self) -> str:
        with self.tx() as db:
            db.execute("INSERT INTO stopped VALUES (1)")
            row = db.execute(
                "SELECT state,fence FROM runs ORDER BY fence DESC LIMIT 1"
            ).fetchone()
            if row and row[0] in (
                "reserved",
                "executing",
                "verifying",
                "rollback_pending",
            ):
                state = (
                    "unknown"
                    if row[0] in ("executing", "rollback_pending")
                    else "escalated"
                )
                now = time.time()
                db.execute(
                    "UPDATE runs SET state=?,changed=? WHERE fence=?",
                    (state, now, row[1]),
                )
                db.execute("INSERT INTO events VALUES (?,?,?)", (row[1], state, now))
            return str(row[0]) if row else "idle"

    def reserve(self, p: Proposal, approval: str, key: bytes) -> int:
        with self.tx() as db:
            now = time.time()
            if db.execute("SELECT 1 FROM stopped").fetchone():
                raise Denied("stopped")
            if (
                not p.issued <= now < p.expires <= p.issued + 120
                or not hmac.compare_digest(sign(p, key), approval)
            ):
                raise Denied("approval")
            prev = db.execute(
                "SELECT state,changed FROM runs ORDER BY fence DESC LIMIT 1"
            ).fetchone()
            if prev and (prev[0] != "recovered" or now - prev[1] < 5):
                raise Denied("locked")
            cursor = db.execute(
                "INSERT OR IGNORE INTO runs(digest,state,changed) VALUES (?,'reserved',?)",
                (p.digest, now),
            )
            if cursor.rowcount != 1 or cursor.lastrowid is None:
                raise Denied("replay")
            fence = cursor.lastrowid
            db.execute("INSERT INTO events VALUES (?,'reserved',?)", (fence, now))
            return fence

    def advance(self, fence: int, digest: str, old: str, new: str) -> None:
        allowed = {
            "reserved": {"executing", "escalated"},
            "executing": {"verifying", "unknown"},
            "verifying": {"recovered", "escalated", "rollback_pending"},
            "rollback_pending": {"rolled_back", "escalated"},
        }
        with self.tx() as db:
            if new not in allowed.get(old, set()):
                raise Denied("transition")
            if (
                new in ("executing", "recovered", "rollback_pending", "rolled_back")
                and db.execute("SELECT 1 FROM stopped").fetchone()
            ):
                raise Denied("stopped")
            now = time.time()
            if (
                db.execute(
                    "UPDATE runs SET state=?,changed=? WHERE fence=? AND digest=? AND state=?",
                    (new, now, fence, digest, old),
                ).rowcount
                != 1
            ):
                raise Denied("fence")
            db.execute("INSERT INTO events VALUES (?,?,?)", (fence, new, now))

    def dispatch(
        self,
        p: Proposal,
        approval: str,
        key: bytes,
        inspect: Callable[[], Proposal],
        sync: Callable[[], None],
    ) -> int:
        fence = self.reserve(p, approval, key)
        try:
            if inspect() != p or not p.issued <= time.time() < p.expires:
                raise Denied("stale")
            self.advance(fence, p.digest, "reserved", "executing")
        except Exception:
            self.advance(fence, p.digest, "reserved", "escalated")
            raise
        try:
            sync()
        except Exception:
            self.advance(fence, p.digest, "executing", "unknown")
            raise
        self.advance(fence, p.digest, "executing", "verifying")
        return fence

    def finish(self, p: Proposal, fence: int, healthy: bool) -> str:
        decision = (
            "recovered"
            if healthy is True and p.verifier == "receipt-v1"
            else "escalated"
        )
        self.advance(fence, p.digest, "verifying", decision)
        return decision

    def rollback_fixture(
        self,
        p: Proposal,
        fence: int,
        grant: str,
        key: bytes,
        restore: Callable[[], None],
        verify: Callable[[], bool],
    ) -> str:
        """Isolated fixture hook only. No Kubernetes adapter is registered."""
        expected = rollback_grant(p, fence, key)
        if (
            not hmac.compare_digest(expected, grant)
            or not p.issued <= time.time() < p.expires
        ):
            raise Denied("rollback approval")
        self.advance(fence, p.digest, "verifying", "rollback_pending")
        try:
            restore()
            ok = verify() is True
        except Exception:
            self.advance(fence, p.digest, "rollback_pending", "escalated")
            raise
        state = "rolled_back" if ok else "escalated"
        self.advance(fence, p.digest, "rollback_pending", state)
        return state


def rollback_grant(p: Proposal, fence: int, key: bytes) -> str:
    if len(key) != 32:
        raise Denied("key")
    return hmac.digest(
        key, f"fixture-rollback-v1:{p.digest}:{fence}".encode(), "sha256"
    ).hex()
