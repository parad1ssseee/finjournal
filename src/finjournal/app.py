from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException

from .adapters.cache import Cache
from .adapters.store import pool
from .api.errors import problem
from .api.routes import api
from .api.security import Auth
from .api.system import router
from .config import Settings
from .domain.model import Fault
from .observability import metrics, tracing


def create_app(settings=None):
    cfg = settings or Settings()

    @asynccontextmanager
    async def lifespan(app):
        app.state.pool.open()
        metrics.version.labels(cfg.app_version).set(1)
        try:
            yield
        finally:
            app.state.draining = True
            app.state.pool.close()
            if app.state.cache.client:
                app.state.cache.client.close()
            if provider:
                provider.shutdown()

    app = FastAPI(
        lifespan=lifespan,
        title="Сальдо",
        openapi_url=None if cfg.app_env == "stage" else "/openapi.json",
    )
    app.state.cfg = cfg
    app.state.draining = False
    app.state.auth = Auth(cfg)
    app.state.cache = Cache(cfg)
    app.state.pool = pool(cfg.database_url.get_secret_value())
    app.middleware("http")(metrics.record)

    @app.exception_handler(Fault)
    async def domain(req, exc):
        metrics.rejects.labels(exc.code).inc()
        return problem(req, exc.code)

    @app.exception_handler(RequestValidationError)
    async def invalid(req, exc):
        return problem(req, "invalid", [str(e["loc"][-1]) for e in exc.errors()])

    @app.exception_handler(HTTPException)
    async def http(req, exc):
        return problem(req, "http-" + str(exc.status_code), status=exc.status_code)

    app.include_router(router)
    app.include_router(api)
    static = Path("frontend/dist")
    if static.is_dir():
        app.mount("/", StaticFiles(directory=static, html=True), name="client")
    provider = tracing.setup(app, cfg)
    return app
