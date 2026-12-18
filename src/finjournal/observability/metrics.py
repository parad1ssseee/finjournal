import json
import re
import time
from datetime import UTC, datetime
from uuid import uuid4

from opentelemetry import trace
from prometheus_client import Counter, Gauge, Histogram
from psycopg import Error
from psycopg_pool import PoolTimeout

from ..api.errors import problem

duration = Histogram(
    "http_duration_seconds",
    "API duration",
    ["route", "result"],
    buckets=[0.01, 0.05, 0.1, 0.25, 0.5, 1, 2, 5],
)
requests = Counter("http_requests", "API requests", ["route", "status"])
pool_used = Gauge("db_used", "Connections in use")
queue = Gauge("pending_events", "Outbox backlog")
version = Gauge("app_build", "Running build", ["version"])
writes = Counter("journal_changes", "Journal changes", ["action", "result"])
rejects = Counter("journal_rejections", "Refusals", ["reason"])


def log(event, level="INFO", **values):
    print(
        json.dumps(
            dict(timestamp=datetime.now(UTC).isoformat(), level=level, event=event, **values)
        ),
        flush=True,
    )


async def record(req, call_next):
    rid = req.headers.get("x-request-id", "")
    req.state.rid = rid if re.fullmatch("[a-zA-Z0-9._-]{1,80}", rid) else str(uuid4())
    begin = time.perf_counter()
    try:
        if req.method in ("POST", "PUT", "PATCH") and (
            int(req.headers.get("content-length", "0")) > req.app.state.cfg.max_body
            or "transfer-encoding" in req.headers
        ):
            response = problem(req, "large")
        else:
            response = await call_next(req)
    except (Error, PoolTimeout):
        response = problem(req, "database")
    except Exception as exc:
        log("request_failed", "ERROR", error=type(exc).__name__, request_id=req.state.rid)
        response = problem(req, "internal")
    status = response.status_code
    route = getattr(req.scope.get("route"), "path", "other")
    elapsed = time.perf_counter() - begin
    if route != "/metrics":
        duration.labels(route, "ok" if status < 400 else "error").observe(elapsed)
        requests.labels(route, status).inc()
        if (
            route in ("/api/v1/entries", "/api/v1/entries/{entry_id}", "/api/v1/limits")
            and req.method != "GET"
        ):
            writes.labels(req.method, "ok" if status < 400 else "error").inc()
        log(
            "request_handled",
            route=route,
            status=status,
            request_id=req.state.rid,
            elapsed_ms=round(elapsed * 1000, 2),
            trace_id=format(trace.get_current_span().get_span_context().trace_id, "032x"),
        )
    response.headers.update(
        {
            "X-Request-Id": req.state.rid,
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "Referrer-Policy": "no-referrer",
            "Cache-Control": "no-store",
        }
    )
    return response
