from __future__ import annotations

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.container import AppContainer
from app.deps import get_container
from app.schemas.api import ConfigUpdateBody
router = APIRouter(prefix="/config", tags=["camera-config"])


@router.get("")
def get_config_v1(c: AppContainer = Depends(get_container)) -> dict:
    return {"config": c.config_store.snapshot(), "runtime_path": str(c.config_store.path)}


@router.post("")
def post_config_v1(body: ConfigUpdateBody, c: AppContainer = Depends(get_container)) -> JSONResponse:
    updated, errors = c.config_store.update_and_persist(body.config)
    if errors:
        return JSONResponse(status_code=400, content={"status": "error", "errors": errors})
    c.camera.restart_stream()
    c.pipeline.reset_latest_frame()
    return JSONResponse({"status": "ok", "config": updated})
