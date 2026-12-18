"""Use a disposable database only. Never run downgrades on an existing journal."""

import concurrent.futures
import os
import statistics
import threading
import time
import uuid
from urllib.parse import urlsplit, urlunsplit

import httpx
import psycopg
import uvicorn
from alembic import command
from alembic.config import Config
from argon2 import PasswordHasher
from psycopg import sql

from finjournal.app import create_app


def experiment():
    url = os.environ["DATABASE_URL"]
    parts = urlsplit(url)
    if parts.hostname not in ["localhost", "127.0.0.1"]:
        raise RuntimeError("local database only")
    name = "fj_exp_" + uuid.uuid4().hex[:12]
    admin = psycopg.connect(url, autocommit=True)
    admin.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name)))
    os.environ["DATABASE_URL"] = urlunsplit(parts._replace(path="/" + name))
    config = Config("alembic.ini")
    server = None
    try:
        for i in range(3):
            command.upgrade(config, "head")
            command.downgrade(config, "base")
            print("migration cycle", i + 1, "OK")
        command.upgrade(config, "head")
        os.environ["APP_ENV"] = "local"
        app = create_app()
        server = uvicorn.Server(
            uvicorn.Config(app, host="127.0.0.1", port=58797, log_level="error", access_log=False)
        )
        t = threading.Thread(target=server.run, daemon=True)
        t.start()
        for _ in range(100):
            if server.started:
                break
            time.sleep(0.1)
        assert server.started
        with (
            psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as db,
            httpx.Client(base_url="http://127.0.0.1:58797", trust_env=False) as client,
        ):
            owner = db.execute(
                "INSERT INTO accounts(login,password_hash) VALUES(%s,%s) RETURNING id",
                ("load_user", PasswordHasher().hash(uuid.uuid4().hex)),
            ).fetchone()[0]
            headers = {"Authorization": "Bearer " + app.state.auth.issue(owner)["access"]}
            prev = 0
            for size in (10000, 50000):
                db.execute(
                    """INSERT INTO entries(owner,dedup,kind,category,day,amount,state)
    SELECT %s,gen_random_uuid(),'expense','Дом',DATE '2024-01-01'+(n%%1000),100,'active'
    FROM generate_series(%s::integer,%s::integer) n""",
                    (owner, prev + 1, size),
                )
                prev = size
                db.execute("ANALYZE entries")
                for stage in ["before", "after"]:
                    with db.transaction(force_rollback=True):
                        if stage == "before":
                            db.execute("DROP INDEX entries_month")
                        plan = db.execute(
                            """EXPLAIN (ANALYZE, BUFFERS) SELECT * FROM entries WHERE owner=%s
      AND state='active' AND day>='2026-03-01' AND day<'2026-04-01' ORDER BY day DESC,id DESC LIMIT 30""",
                            (owner,),
                        ).fetchall()
                        print("PLAN", size, stage, "\n" + "\n".join(r[0] for r in plan))

                def request():
                    a = time.perf_counter()
                    r = client.get("/api/v1/reports?month=2026-03", headers=headers)
                    assert r.status_code == 200 and r.json()["expense"] == size * 31 // 10
                    return (time.perf_counter() - a) * 1000

                request()
                with concurrent.futures.ThreadPoolExecutor(12) as executor:
                    begin = time.perf_counter()
                    tasks = []
                    for j in range(200):
                        time.sleep(max(0, begin + j / 20 - time.perf_counter()))
                        tasks.append(executor.submit(request))
                    times = sorted(t.result() for t in tasks)
                    print(
                        "RESULT",
                        size,
                        len(times),
                        "p95_ms",
                        round(times[189], 2),
                        "median_ms",
                        round(statistics.median(times), 2),
                        "seconds",
                        round(time.perf_counter() - begin, 2),
                    )
    finally:
        if server and server.started:
            server.should_exit = True
            t.join(8)
        admin.execute(sql.SQL("DROP DATABASE {} WITH (FORCE)").format(sql.Identifier(name)))
        admin.close()
        os.environ["DATABASE_URL"] = url


if __name__ == "__main__":
    experiment()
