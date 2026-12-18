from alembic import op

revision = "0005"
down_revision = "0004"


def upgrade():
    op.execute("""CREATE TABLE outbox(id uuid PRIMARY KEY, created_at timestamptz NOT NULL DEFAULT now(), owner bigint NOT NULL REFERENCES accounts(id) ON DELETE RESTRICT, kind text NOT NULL CHECK(length(trim(kind))>0), item_id bigint NOT NULL, month text NOT NULL, version bigint NOT NULL, sent_at timestamptz);
CREATE INDEX pending ON outbox(created_at) WHERE sent_at IS NULL;
CREATE TABLE audit_log(id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, created_at timestamptz NOT NULL DEFAULT now(), owner bigint NOT NULL REFERENCES accounts(id) ON DELETE RESTRICT, event_id uuid NOT NULL UNIQUE REFERENCES outbox(id), kind text NOT NULL, item_id bigint NOT NULL);
CREATE FUNCTION immutable_audit() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'append only'; END; $$;
CREATE TRIGGER append_only BEFORE UPDATE OR DELETE OR TRUNCATE ON audit_log FOR EACH STATEMENT EXECUTE FUNCTION immutable_audit();""")


def downgrade():
    op.execute("""DROP TABLE audit_log,outbox; DROP FUNCTION immutable_audit();""")
