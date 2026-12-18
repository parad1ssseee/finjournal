import asyncio
from typing import cast

import uvicorn
from fastapi import FastAPI

from .app import create_app


class Server(uvicorn.Server):
    def handle_exit(self, sig, frame):
        if cast(FastAPI, self.config.app).state.draining:
            super().handle_exit(sig, frame)
            return
        cast(FastAPI, self.config.app).state.draining = True
        asyncio.get_running_loop().call_later(2, super().handle_exit, sig, frame)


def main():
    app = create_app()
    cfg = app.state.cfg
    host = "127.0.0.1" if cfg.app_env == "local" else "0.0.0.0"
    Server(
        uvicorn.Config(
            app,
            host=host,
            port=cfg.port,
            access_log=False,
            timeout_graceful_shutdown=15,
            log_level="warning",
        )
    ).run()


if __name__ == "__main__":
    main()
