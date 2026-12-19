from fastapi import FastAPI

from .api.system import router
from .config import Settings

def create_app(settings=None):
    app = FastAPI(title="Сальдо")
    app.state.cfg = settings or Settings()
    app.include_router(router)
    return app
