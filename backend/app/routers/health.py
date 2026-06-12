from __future__ import annotations

import shutil

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.container import AppContainer
from app.deps import get_container
from app.health_probe import local_camera_health_payload

router = APIRouter(tags=["health"])


@router.get("/health")
def health(c: AppContainer = Depends(get_container)) -> JSONResponse:
    body, code = local_camera_health_payload(c)
    return JSONResponse(status_code=code, content=body)


@router.get("/ready")
def ready(c: AppContainer = Depends(get_container)) -> JSONResponse:
    """Stricter readiness: streaming pipeline can produce frames."""
    capture_mode = c.config_store.snapshot()["CAPTURE_MODE"]
    if capture_mode == "rpicam":
        ok = c.camera.rpicam_proc is not None and c.camera.rpicam_proc.poll() is None
        if ok and shutil.which("rpicam-vid"):
            return JSONResponse({"status": "ready", "capture": "rpicam"})
        return JSONResponse(
            status_code=503,
            content={"status": "not_ready", "detail": "rpicam pipeline not running"},
        )
    if c.camera.capture is not None and c.camera.capture.isOpened():
        return JSONResponse({"status": "ready", "capture": "opencv"})
    return JSONResponse(
        status_code=503,
        content={"status": "not_ready", "detail": "camera not opened"},
    )
