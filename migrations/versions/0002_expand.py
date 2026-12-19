from alembic import op

revision = "0002"
down_revision = "0001"


def upgrade():
    op.execute(
        """ALTER TABLE entries ADD COLUMN state text DEFAULT 'active' CHECK(state IN ('active','void'));"""
    )


def downgrade():
    op.execute("""ALTER TABLE entries DROP COLUMN state;""")
