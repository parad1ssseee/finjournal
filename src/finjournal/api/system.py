from fastapi import APIRouter, Request

router = APIRouter()

@router.get("/health")
def health():
    return {"status": "ok"}

@router.get("/version")
def version(req: Request):
    cfg = req.app.state.cfg
    return {"version": cfg.app_version, "environment": cfg.app_env}
