"""Add a distinct read-only mode without changing replay identifiers."""

from alembic import op

revision = "004"
down_revision = "003"


def upgrade() -> None:
    op.execute("""
        ALTER TABLE jobs DROP CONSTRAINT jobs_snapshot_check;
        ALTER TABLE jobs ADD CONSTRAINT jobs_snapshot_check
          CHECK (snapshot IN ('d14','d22','observe-v1'));
    """)


def downgrade() -> None:
    op.execute("""
        ALTER TABLE jobs DROP CONSTRAINT jobs_snapshot_check;
        ALTER TABLE jobs ADD CONSTRAINT jobs_snapshot_check CHECK (snapshot IN ('d14','d22'));
    """)
