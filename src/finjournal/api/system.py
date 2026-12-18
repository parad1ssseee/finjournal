import socket
from urllib.parse import urlparse

from fastapi import APIRouter, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, Gauge, generate_latest

from ..observability.metrics import pool_used, queue

router = APIRouter()
readiness = Gauge("journal_ready", "Database available at scrape")


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/version")
def version(req: Request):
    c = req.app.state.cfg
    return {"version": c.app_version, "environment": c.app_env}


@router.get("/ready")
def ready(req: Request, res: Response):
    state = req.app.state
    checks = {"database": False, "cache": False, "broker": False}
    try:
        with state.pool.connection(timeout=0.6) as db:
            db.execute("SELECT 1 FROM accounts LIMIT 1")
            checks["database"] = True
    except Exception:
        pass
    try:
        checks["cache"] = state.cache.ping()
    except Exception:
        pass
    if state.cfg.app_env != "local":
        try:
            url = urlparse(state.cfg.broker_url.get_secret_value())
            with socket.create_connection(
                (url.hostname or "localhost", url.port or 5672), timeout=0.4
            ):
                checks["broker"] = True
        except OSError:
            pass
    status = "ready" if all(checks.values()) else "degraded"
    if state.draining or not checks["database"]:
        status = "unavailable"
        res.status_code = 503
    return dict(status=status, checks=checks)


@router.get("/metrics", include_in_schema=False)
def metrics(req: Request):
    pool = req.app.state.pool
    stats = pool.get_stats()
    pool_used.set(stats.get("pool_size", 0) - stats.get("pool_available", 0))
    try:
        with pool.connection(timeout=0.4) as db:
            readiness.set(1)
            queue.set(
                db.execute("SELECT count(*) AS n FROM outbox WHERE sent_at IS NULL").fetchone()["n"]
            )
    except Exception:
        readiness.set(0)
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
