from uuid import uuid4

from psycopg import Connection
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from ..domain.model import Budget, Entry, period

COLUMNS = "id,day,kind,category,amount,state"
ACTIVE = "owner=%s AND day>=%s AND day<%s AND state='active'"
INSERT = f"""INSERT INTO entries(owner,dedup,day,kind,category,amount,state)
VALUES (%s,%s,%s,%s,%s,%s,'active') ON CONFLICT(owner,dedup) DO NOTHING RETURNING {COLUMNS}"""
FIND = f"SELECT {COLUMNS} FROM entries WHERE owner=%s AND dedup=%s"
LOCK = f"SELECT owner,{COLUMNS} FROM entries WHERE id=%s FOR UPDATE"
PAGE = f"SELECT {COLUMNS} FROM entries WHERE {ACTIVE} ORDER BY day DESC,id DESC LIMIT %s OFFSET %s"
TOTAL = f"SELECT kind,category,sum(amount)::bigint AS amount FROM entries WHERE {ACTIVE} GROUP BY kind,category"
PLAN = """INSERT INTO budgets(owner,month,category,amount) VALUES (%s,%s,%s,%s)
ON CONFLICT(owner,month,category) DO UPDATE SET amount=excluded.amount RETURNING id"""


def pool(url):
    return ConnectionPool(
        url,
        min_size=1,
        max_size=8,
        timeout=3,
        kwargs=dict(
            autocommit=True,
            row_factory=dict_row,
            options="-c statement_timeout=5000",
            connect_timeout=3,
        ),
        open=False,
    )


class Store:
    def __init__(self, db: Connection[dict]):
        self.db = db

    def transaction(self):
        return self.db.transaction()

    def insert(self, owner, key, item):
        data = self.db.execute(
            INSERT, (owner, key, item.day, item.kind, item.category, item.amount)
        ).fetchone()
        new = data is not None
        if data is None:
            data = self.db.execute(FIND, (owner, key)).fetchone()
        assert data
        return Entry(**data), new

    def get(self, entry_id):
        row = self.db.execute(LOCK, (entry_id,)).fetchone()
        if not row:
            return None
        return row.pop("owner"), Entry(**row)

    def void(self, entry_id):
        self.db.execute("UPDATE entries SET state='void' WHERE id=%s", (entry_id,))

    def event(self, owner, kind, item_id, month):
        key = uuid4()
        row = self.db.execute(
            "UPDATE accounts SET version=version+1 WHERE id=%s RETURNING version", (owner,)
        ).fetchone()
        assert row
        self.db.execute(
            "INSERT INTO outbox(id,owner,kind,item_id,month,version) VALUES (%s,%s,%s,%s,%s,%s)",
            (key, owner, kind, item_id, month, row["version"]),
        )
        self.db.execute(
            "INSERT INTO audit_log(owner,event_id,kind,item_id) VALUES (%s,%s,%s,%s)",
            (owner, key, kind, item_id),
        )

    def version(self, owner):
        row = self.db.execute("SELECT version FROM accounts WHERE id=%s", (owner,)).fetchone()
        assert row
        return row["version"]

    def set_limit(self, owner, month, budget):
        row = self.db.execute(
            PLAN, (owner, period(month)[0], budget.category, budget.amount)
        ).fetchone()
        assert row
        return row["id"]

    def totals(self, owner, month):
        start, end = period(month)
        rows = self.db.execute(TOTAL, (owner, start, end)).fetchall()
        plans = self.db.execute(
            "SELECT category,amount FROM budgets WHERE owner=%s AND month=%s", (owner, start)
        ).fetchall()
        return [(r["kind"], r["category"], r["amount"]) for r in rows], [Budget(**p) for p in plans]

    def history(self, owner, month, limit, offset):
        args = (owner, *period(month))
        with self.db.transaction():
            self.db.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
            items = self.db.execute(PAGE, (*args, limit, offset)).fetchall()
            row = self.db.execute(
                f"SELECT count(*) AS n FROM entries WHERE {ACTIVE}", args
            ).fetchone()
            assert row
            return dict(items=items, total=row["n"])
