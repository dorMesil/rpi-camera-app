"""Shared camera health evaluation (used by /health and /api/system/status)."""

from __future__ import annotations

import shutil
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from app.container import AppContainer


def local_camera_health_payload(c: AppContainer) -> tuple[dict[str, Any], int]:
    """Return (json_body, http_status) matching GET /health semantics."""
    capture_mode = c.config_store.snapshot()["CAPTURE_MODE"]
    if capture_mode == "rpicam" and c.camera.running:
        if shutil.which("rpicam-vid"):
            return ({"status": "ok", "capture": "rpicam"}, 200)
        return ({"status": "degraded", "detail": "rpicam-vid missing"}, 503)
    if c.camera.capture is not None and c.camera.capture.isOpened():
        return ({"status": "ok"}, 200)
    return ({"status": "degraded", "detail": "camera not ready"}, 503)
