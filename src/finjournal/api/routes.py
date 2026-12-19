from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Path, Query, Request, Response
from opentelemetry import trace

from ..domain.model import Budget, Entry
from ..services.ledger import Ledger
from . import schemas as s
from .dependencies import ledger, limited, user

api = APIRouter(prefix="/api/v1")
Owner = Annotated[int, Depends(user)]
Service = Annotated[Ledger, Depends(ledger)]


@api.post("/users", status_code=201, response_model=s.Tokens, dependencies=[Depends(limited)])
def register(req: Request, response: Response, body: s.Credentials):
    with req.app.state.pool.connection() as db:
        uid, tokens = req.app.state.auth.register(db, body)
        response.headers["Location"] = f"/api/v1/users/{uid}"
        return tokens


@api.post("/sessions", response_model=s.Tokens, dependencies=[Depends(limited)])
def login(req: Request, body: s.Credentials):
    with req.app.state.pool.connection() as db:
        return req.app.state.auth.login(db, body)


@api.post("/sessions/refresh", response_model=s.Tokens, dependencies=[Depends(limited)])
def refresh(req: Request, body: s.Refresh):
    auth = req.app.state.auth
    return auth.issue(auth.verify(body.refresh, "refresh"))


@api.post("/entries", status_code=201, response_model=s.Entry)
def create(
    body: s.Create,
    response: Response,
    owner: Owner,
    service: Service,
    idempotency_key: Annotated[UUID, Header()],
):
    item = service.add(owner, str(idempotency_key), Entry(id=0, **body.model_dump()))
    response.headers["Location"] = f"/api/v1/entries/{item.id}"
    return item


@api.get("/entries", response_model=s.History)
def history(
    month: s.Month,
    owner: Owner,
    service: Service,
    limit: int = Query(30, ge=1, le=100),
    offset: int = Query(0, ge=0, le=2147483647),
):
    return service.history(owner, month, limit, offset)


@api.delete("/entries/{entry_id}", response_model=s.Entry)
def cancel(owner: Owner, service: Service, entry_id: int = Path(gt=0, le=9223372036854775807)):
    return service.cancel(owner, entry_id)


@api.put("/limits", response_model=s.Limit)
def plan(body: s.Limit, owner: Owner, service: Service):
    service.budget(owner, body.month, Budget(body.category, body.amount))
    return body


@api.get("/reports", response_model=s.Report)
def report(month: s.Month, owner: Owner, service: Service):
    with trace.get_tracer(__name__).start_as_current_span("monthly.report"):
        return service.report(owner, month)
