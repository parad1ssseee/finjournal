import uvicorn

from .app import create_app

def main():
    app = create_app()
    cfg = app.state.cfg
    uvicorn.run(app, host="127.0.0.1" if cfg.app_env == "local" else "0.0.0.0", port=cfg.port)

if __name__ == "__main__":
    main()
