from alembic import op

revision = "0001"
down_revision = None


def upgrade():
    op.execute("""CREATE TABLE accounts(id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, created_at timestamptz NOT NULL DEFAULT now(),login text NOT NULL UNIQUE CHECK(login ~ '^[a-z0-9_]{3,32}$'), password_hash text NOT NULL CHECK(left(password_hash,10)='$argon2id$'), version bigint NOT NULL DEFAULT 0);
CREATE TABLE entries(id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, created_at timestamptz NOT NULL DEFAULT now(), owner bigint NOT NULL REFERENCES accounts(id) ON DELETE RESTRICT, dedup uuid NOT NULL, day date NOT NULL CHECK(day >= '1900-01-01' AND day < '2100-01-01'), kind text NOT NULL CHECK(kind IN ('income','expense')), amount bigint NOT NULL CHECK(amount BETWEEN 1 AND 99999999999), category text NOT NULL CHECK(category IN ('Продукты','Транспорт','Дом','Досуг','Здоровье','Другое')), UNIQUE(owner,dedup));
CREATE TABLE budgets(id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, created_at timestamptz NOT NULL DEFAULT now(), owner bigint NOT NULL REFERENCES accounts(id) ON DELETE RESTRICT, month date NOT NULL CHECK(extract(day from month)=1), category text NOT NULL CHECK(category IN ('Продукты','Транспорт','Дом','Досуг','Здоровье','Другое')), amount bigint NOT NULL CHECK(amount BETWEEN 1 AND 99999999999), UNIQUE(owner,month,category));""")


def downgrade():
    op.execute("""DROP TABLE budgets, entries, accounts;""")
