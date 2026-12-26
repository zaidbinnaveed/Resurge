"""Loopback-only development interface for one configured lab scope."""

import hashlib
import os
import secrets
from typing import Annotated, Any
from uuid import UUID, uuid4

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import Connection, Engine, text
from sqlalchemy.exc import SQLAlchemyError

from resurge.domain import State
from resurge.storage import Conflict, database, record, transition


class Alert(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    fingerprint: str = Field(pattern=r"^[a-zA-Z0-9_-]{1,128}$")
    severity: int = Field(ge=1, le=5)


Key = Annotated[str, Header(alias="Idempotency-Key", pattern=r"^[a-zA-Z0-9_-]{1,96}$")]


def reserve(db: Connection, scope: str, key: str, body: str) -> tuple[UUID, bool]:
    digest = hashlib.sha256(body.encode()).hexdigest()
    args = {"scope": scope, "key": key, "digest": digest, "id": uuid4()}
    inserted = db.execute(
        text("""
        INSERT INTO requests VALUES (:scope,'operator',:key,:digest,:id)
        ON CONFLICT DO NOTHING RETURNING result
    """),
        args,
    ).scalar()
    if inserted:
        return inserted, True
    row = db.execute(
        text("""
        SELECT digest,result FROM requests WHERE scope=:scope AND actor='operator' AND key=:key
    """),
        args,
    ).one()
    if row.digest != digest:
        raise Conflict
    return row.result, False


def create_app(engine: Engine | None = None) -> FastAPI:
    engine = engine or database()
    scope = os.environ["RESURGE_SCOPE"]
    operator = os.environ["RESURGE_OPERATOR"]
    auditor = os.environ["RESURGE_AUDITOR"]
    if (
        not scope
        or len(scope) > 64
        or len(operator) < 32
        or len(auditor) < 32
        or operator == auditor
    ):
        raise ValueError("invalid local credentials or scope")
    app = FastAPI(
        title="RESURGE replay",
        version="1.0",
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )

    def access(
        authorization: Annotated[str | None, Header()] = None,
        x_scope: Annotated[str | None, Header()] = None,
    ) -> str:
        raw = (authorization or "").encode()
        if secrets.compare_digest(raw, ("Bearer " + operator).encode()):
            role = "operator"
        elif secrets.compare_digest(raw, ("Bearer " + auditor).encode()):
            role = "auditor"
        else:
            raise HTTPException(401)
        if x_scope != scope:
            raise HTTPException(403)
        return role

    def write(role: str = Depends(access)) -> None:
        if role != "operator":
            raise HTTPException(403)

    def problem(status: int) -> JSONResponse:
        return JSONResponse(
            {"type": "about:blank", "title": "Request rejected", "status": status},
            status,
            media_type="application/problem+json",
        )

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, exc: HTTPException) -> JSONResponse:
        return problem(exc.status_code)

    @app.exception_handler(RequestValidationError)
    async def invalid(request: Request, exc: RequestValidationError) -> JSONResponse:
        return problem(422)

    @app.exception_handler(Conflict)
    async def conflict(request: Request, exc: Conflict) -> JSONResponse:
        return problem(409)

    @app.exception_handler(SQLAlchemyError)
    async def unavailable(request: Request, exc: SQLAlchemyError) -> JSONResponse:
        return problem(503)

    @app.middleware("http")
    async def request_id(request: Request, call_next: Any) -> Any:
        size = request.headers.get("content-length", "0")
        if request.headers.get("transfer-encoding"):
            response = problem(411)
        elif not size.isdecimal() or len(size) > 5 or int(size) > 4096:
            response = problem(413)
        else:
            response = await call_next(request)
        response.headers["X-Request-ID"] = str(uuid4())
        return response

    @app.get("/health/live")
    def live() -> dict[str, bool]:
        return {"live": True}

    @app.get("/health/ready")
    def ready() -> dict[str, bool]:
        with engine.connect() as db:
            if (
                db.execute(
                    text("SELECT version_num FROM alembic_version")
                ).scalar_one_or_none()
                != "003"
            ):
                raise HTTPException(503)
            db.execute(text("SELECT id FROM jobs LIMIT 0"))
        return {"ready": True}

    @app.post("/v1/incidents", dependencies=[Depends(write)], status_code=201)
    def ingest(alert: Alert, key: Key) -> dict[str, UUID]:
        with engine.begin() as db:
            uid, new = reserve(db, scope, key, alert.model_dump_json())
            if new:
                args = {"id": uid, "scope": scope, **alert.model_dump()}
                inserted = db.execute(
                    text("""
                    INSERT INTO incidents(id,scope,fingerprint,severity,state)
                    VALUES (:id,:scope,:fingerprint,:severity,'detected')
                    ON CONFLICT(scope,fingerprint) DO NOTHING RETURNING id
                """),
                    args,
                ).scalar()
                if not inserted:
                    # Never store a reservation pointing at an absent incident.
                    raise Conflict
                record(db, uid, "operator", "detected")
            return {"id": uid}

    def authorized(db: Connection, uid: UUID) -> dict[str, Any]:
        row = (
            db.execute(
                text("""
            SELECT id,state,severity,version FROM incidents WHERE id=:id AND scope=:scope
        """),
                {"id": uid, "scope": scope},
            )
            .mappings()
            .first()
        )
        if not row:
            raise HTTPException(404)
        return dict(row)

    @app.get("/v1/incidents", dependencies=[Depends(access)])
    def listing(
        cursor: int = Query(0, ge=0, le=2**63 - 1), limit: int = Query(20, ge=1, le=100)
    ) -> list[dict[str, Any]]:
        with engine.connect() as db:
            return [
                dict(row)
                for row in db.execute(
                    text("""
                SELECT seq AS cursor,id,state,severity FROM incidents
                WHERE scope=:scope AND seq>:cursor ORDER BY seq LIMIT :limit
            """),
                    {"scope": scope, "cursor": cursor, "limit": limit},
                ).mappings()
            ]

    @app.get("/v1/incidents/{uid}", dependencies=[Depends(access)])
    def detail(uid: UUID) -> dict[str, Any]:
        with engine.connect() as db:
            return authorized(db, uid)

    @app.post(
        "/v1/incidents/{uid}/diagnostic-runs",
        dependencies=[Depends(write)],
        status_code=202,
    )
    def enqueue(uid: UUID, key: Key) -> dict[str, UUID]:
        with engine.begin() as db:
            authorized(db, uid)
            job, new = reserve(db, scope, key, f"run/{uid}")
            if new:
                transition(db, uid, "operator", State.TRIAGED)
                db.execute(
                    text("INSERT INTO jobs(id,incident) VALUES (:id,:uid)"),
                    {"id": job, "uid": uid},
                )
            return {"id": job}

    @app.post("/v1/incidents/{uid}/cancel", dependencies=[Depends(write)])
    def cancel(uid: UUID, key: Key) -> dict[str, UUID]:
        with engine.begin() as db:
            authorized(db, uid)
            _, new = reserve(db, scope, key, f"cancel/{uid}")
            if new:
                db.execute(
                    text("SELECT id FROM jobs WHERE incident=:id FOR UPDATE"),
                    {"id": uid},
                )
                transition(db, uid, "operator", State.CANCELLING)
                db.execute(
                    text("UPDATE jobs SET status='cancelled' WHERE incident=:id"),
                    {"id": uid},
                )
                transition(db, uid, "operator", State.CANCELLED)
            return {"id": uid}

    @app.get("/v1/diagnostic-runs/{job}", dependencies=[Depends(access)])
    def run(job: UUID) -> dict[str, Any]:
        with engine.connect() as db:
            row = (
                db.execute(
                    text("""
                SELECT j.id,j.status,j.generation FROM jobs j JOIN incidents i ON i.id=j.incident
                WHERE j.id=:job AND i.scope=:scope
            """),
                    {"job": job, "scope": scope},
                )
                .mappings()
                .first()
            )
            if not row:
                raise HTTPException(404)
            return dict(row)

    @app.get("/v1/incidents/{uid}/evidence", dependencies=[Depends(access)])
    def evidence(uid: UUID) -> list[dict[str, Any]]:
        with engine.connect() as db:
            authorized(db, uid)
            return [
                dict(r)
                for r in db.execute(
                    text(
                        "SELECT id,run,source,summary,observed_at FROM evidence WHERE incident=:id"
                    ),
                    {"id": uid},
                ).mappings()
            ]

    @app.get("/v1/incidents/{uid}/audit", dependencies=[Depends(access)])
    def audit(uid: UUID) -> list[dict[str, Any]]:
        with engine.connect() as db:
            authorized(db, uid)
            return [
                dict(r)
                for r in db.execute(
                    text(
                        "SELECT seq,event,actor,recorded_at FROM audit WHERE incident=:id ORDER BY seq"
                    ),
                    {"id": uid},
                ).mappings()
            ]

    return app
