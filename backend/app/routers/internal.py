from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from fastapi.responses import Response

from app.container import AppContainer
from app.deps import get_container, require_internal_auth

router = APIRouter(prefix="/internal", tags=["internal"])


@router.post("/snapshot", dependencies=[Depends(require_internal_auth)])
def internal_snapshot(request: Request, c: AppContainer = Depends(get_container)) -> Response:
    cfg = c.config_store.snapshot()
    quality = int(cfg.get("JPEG_QUALITY", 70))
    if not c.camera.open():
        return Response(status_code=503)
    jpeg = c.camera.read_jpeg(jpeg_quality=quality)
    if jpeg is None:
        return Response(status_code=503)
    response = Response(content=jpeg, media_type="image/jpeg")
    rid = getattr(request.state, "request_id", None)
    if rid:
        response.headers["X-Request-Id"] = rid
    return response
