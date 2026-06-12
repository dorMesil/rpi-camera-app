from __future__ import annotations

from fastapi import Depends
from fastapi import APIRouter
from fastapi.responses import Response, StreamingResponse

from app.container import AppContainer
from app.deps import get_container

router = APIRouter(tags=["stream"])

_STREAM_HEADERS = {
    "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
    "Pragma": "no-cache",
    "Expires": "0",
    "X-Accel-Buffering": "no",
}


@router.head("/video_feed")
def video_feed_head() -> Response:
    """Support HEAD for probes (e.g. deploy-and-verify-pi.sh uses curl -I)."""
    return Response(
        status_code=200,
        media_type="multipart/x-mixed-replace; boundary=frame",
        headers=dict(_STREAM_HEADERS),
    )


@router.get("/video_feed")
def video_feed(c: AppContainer = Depends(get_container)) -> StreamingResponse:
    return StreamingResponse(
        c.pipeline.iter_mjpeg_frames(),
        media_type="multipart/x-mixed-replace; boundary=frame",
        headers=dict(_STREAM_HEADERS),
    )
