"""Disjoint development replay jobs. Null retains the original fixture contract."""

from alembic import op

revision = "003"
down_revision = "002"


def upgrade() -> None:
    op.execute(
        "ALTER TABLE jobs ADD COLUMN snapshot text CHECK (snapshot IN ('d14','d22'))"
    )


def downgrade() -> None:
    op.execute("""
        DO $$ BEGIN
          IF EXISTS (SELECT 1 FROM jobs WHERE snapshot IS NOT NULL) THEN
             RAISE EXCEPTION 'archive replay database before downgrade';
          END IF;
        END $$;
        ALTER TABLE jobs DROP COLUMN snapshot
    """)
