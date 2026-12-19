from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from psycopg import Error
from psycopg_pool import PoolTimeout
from starlette.exceptions import HTTPException

from .adapters.cache import Cache
from .adapters.store import pool
from .api.errors import problem
from .api.routes import api
from .api.security import Auth
from .api.system import router
from .config import Settings
from .domain.model import Fault

def create_app(settings=None):
    cfg = settings or Settings()

    @asynccontextmanager
    async def lifespan(app):
        app.state.pool.open()
        try:
            yield
        finally:
            app.state.pool.close()
            if app.state.cache is not None and app.state.cache.client:
                app.state.cache.client.close()

    app = FastAPI(lifespan=lifespan, title="Сальдо")
    app.state.cfg = cfg
    app.state.draining = False
    app.state.auth = Auth(cfg)
    app.state.cache = Cache(cfg)
    app.state.pool = pool(cfg.database_url.get_secret_value())

    @app.middleware("http")
    async def request_context(req, call_next):
        req.state.rid = str(uuid4())
        if int(req.headers.get("content-length", "0")) > cfg.max_body:
            response = problem(req, "large")
        else:
            try:
                response = await call_next(req)
            except (Error, PoolTimeout):
                response = problem(req, "database")
        response.headers["X-Request-Id"] = req.state.rid
        return response

    @app.exception_handler(Fault)
    async def domain(req, exc):
        return problem(req, exc.code)

    @app.exception_handler(RequestValidationError)
    async def invalid(req, exc):
        return problem(req, "invalid", [str(e["loc"][-1]) for e in exc.errors()])

    @app.exception_handler(HTTPException)
    async def http(req, exc):
        return problem(req, "http-" + str(exc.status_code), status=exc.status_code)

    app.include_router(router)
    app.include_router(api)
    return app
