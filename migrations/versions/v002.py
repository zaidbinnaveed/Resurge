"""Permit readiness to read the installed revision."""

from alembic import op

revision = "002"
down_revision = "001"


def upgrade() -> None:
    op.execute("GRANT SELECT ON alembic_version TO resurge_app")


def downgrade() -> None:
    op.execute("REVOKE SELECT ON alembic_version FROM resurge_app")
