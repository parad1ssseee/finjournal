from alembic import op

revision = "0003"
down_revision = "0002"


def upgrade():
    op.execute(
        """UPDATE entries SET state='active' WHERE state IS NULL; ALTER TABLE entries ALTER COLUMN state SET NOT NULL;"""
    )


def downgrade():
    op.execute("""-- Устаревшие NULL восстановить нельзя.
ALTER TABLE entries ALTER COLUMN state DROP NOT NULL;""")
