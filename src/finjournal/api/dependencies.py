from fastapi import Header, Request

from ..adapters.store import Store
from ..domain.model import Fault
from ..services.ledger import Ledger


def user(request: Request, authorization: str = Header(default="")) -> int:
    if not authorization.startswith("Bearer "):
        raise Fault("auth")
    return request.app.state.auth.verify(authorization[7:], "access")


def ledger(request: Request):
    with request.app.state.pool.connection() as conn:
        yield Ledger(Store(conn), request.app.state.cache)


def limited(request: Request):
    request.app.state.auth.throttle(request.client.host if request.client else "local")
