from alembic import op

revision = "0004"
down_revision = "0003"


def upgrade():
    op.execute("""ALTER TABLE entries ALTER COLUMN state DROP DEFAULT;
-- Выборка активных операций одного владельца по месяцу в обратном порядке
CREATE INDEX entries_month ON entries(owner,day DESC,id DESC) WHERE state='active';""")


def downgrade():
    op.execute(
        """DROP INDEX entries_month; ALTER TABLE entries ALTER COLUMN state SET DEFAULT 'active';"""
    )
