import os
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from uuid import uuid4

import psycopg
import pytest
from argon2 import PasswordHasher
from psycopg.rows import dict_row

from finjournal.adapters.store import Store
from finjournal.domain.model import Entry
from finjournal.services.ledger import Ledger

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(not os.getenv("DATABASE_URL"), reason="needs database"),
]


def connect():
    return psycopg.connect(os.environ["DATABASE_URL"], autocommit=True, row_factory=dict_row)


def account(db):
    return db.execute(
        "INSERT INTO accounts(login,password_hash) VALUES(%s,%s) RETURNING id",
        (uuid4().hex, PasswordHasher().hash(uuid4().hex)),
    ).fetchone()["id"]


def test_atomic_rollback():
    with connect() as db:
        owner = account(db)
        with pytest.raises(RuntimeError):
            with db.transaction():
                Ledger(Store(db)).add(
                    owner, str(uuid4()), Entry(0, date(2026, 1, 1), "expense", "Дом", 10)
                )
                raise RuntimeError()
        for table in ("entries", "outbox", "audit_log"):
            assert (
                db.execute(
                    psycopg.sql.SQL("SELECT count(*) n FROM {} WHERE owner=%s").format(
                        psycopg.sql.Identifier(table)
                    ),
                    (owner,),
                ).fetchone()["n"]
                == 0
            )


def test_concurrent_retry():
    with connect() as db:
        owner = account(db)
        key = str(uuid4())

        def add(_):
            with connect() as other:
                return Ledger(Store(other)).add(
                    owner, key, Entry(0, date(2026, 3, 1), "income", "Дом", 100)
                )

        with ThreadPoolExecutor(max_workers=2) as pool:
            a, b = pool.map(add, [0, 1])
        assert a.id == b.id
        assert (
            db.execute("SELECT count(*) n FROM outbox WHERE owner=%s", (owner,)).fetchone()["n"]
            == 1
        )
        with pytest.raises(psycopg.errors.RaiseException):
            db.execute("DELETE FROM audit_log WHERE owner=%s", (owner,))
