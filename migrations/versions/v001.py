"""Replay incident storage. Migration role owns tables, runtime cannot edit audit."""

from alembic import op

revision = "001"
down_revision = None


def upgrade() -> None:
    op.execute("""
    CREATE TABLE incidents (
        seq bigint GENERATED ALWAYS AS IDENTITY UNIQUE,
        id uuid PRIMARY KEY,
        scope varchar(64) NOT NULL,
        fingerprint varchar(128) NOT NULL,
        severity smallint NOT NULL CHECK (severity BETWEEN 1 AND 5),
        state varchar(32) NOT NULL,
        version integer NOT NULL DEFAULT 0,
        created_at timestamptz NOT NULL DEFAULT now(),
        UNIQUE(scope, fingerprint)
    );
    CREATE TABLE requests (
        scope text NOT NULL, actor text NOT NULL, key text NOT NULL,
        digest char(64) NOT NULL, result uuid NOT NULL,
        PRIMARY KEY(scope, actor, key)
    );
    CREATE TABLE jobs (
        id uuid PRIMARY KEY, incident uuid UNIQUE NOT NULL REFERENCES incidents,
        owner uuid, generation integer NOT NULL DEFAULT 0,
        lease_until timestamptz, status text NOT NULL DEFAULT 'queued'
          CHECK (status IN ('queued','running','completed','cancelled','failed')),
        created_at timestamptz NOT NULL DEFAULT now()
    );
    CREATE TABLE evidence (
        id uuid PRIMARY KEY, incident uuid NOT NULL REFERENCES incidents,
        run uuid UNIQUE NOT NULL REFERENCES jobs, source text NOT NULL,
        observed_at timestamptz NOT NULL DEFAULT now(), summary text NOT NULL
    );
    CREATE TABLE audit (
        seq bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        incident uuid NOT NULL REFERENCES incidents, actor text NOT NULL,
        event text NOT NULL, recorded_at timestamptz NOT NULL DEFAULT now()
    );
    GRANT SELECT, INSERT ON incidents, requests, jobs, evidence, audit TO resurge_app;
    GRANT UPDATE (state, version) ON incidents TO resurge_app;
    GRANT UPDATE (owner, generation, lease_until, status) ON jobs TO resurge_app;
    """)


def downgrade() -> None:
    op.execute("DROP TABLE audit, evidence, jobs, requests, incidents")
