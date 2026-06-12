from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any, Callable, Protocol

import requests as http_requests

from app.exceptions import SnapshotCaptureError
from app.services.camera import CameraService

logger = logging.getLogger(__name__)


class SnapshotProvider(Protocol):
    def capture_snapshot(self, request_id: str | None = None) -> bytes | None:
        ...


@dataclass
class LocalCameraSnapshotProvider:
    camera: CameraService
    cam_config: Callable[[], dict[str, Any]]

    def capture_snapshot(self, request_id: str | None = None) -> bytes | None:
        cfg = self.cam_config()
        quality = int(cfg.get("JPEG_QUALITY", 70))
        if not self.camera.open():
            raise SnapshotCaptureError("Local camera did not open (check device, CAPTURE_MODE, and locks)")
        jpeg = self.camera.read_jpeg(jpeg_quality=quality)
        if jpeg is None:
            raise SnapshotCaptureError("Local camera returned no JPEG frame")
        return jpeg


@dataclass
class HttpCameraSnapshotProvider:
    base_url: str
    api_token: str = ""
    timeout_seconds: int = 15

    def capture_snapshot(self, request_id: str | None = None) -> bytes | None:
        url = self.base_url.rstrip("/") + "/internal/snapshot"
        headers: dict[str, str] = {}
        if self.api_token:
            headers["Authorization"] = f"Bearer {self.api_token}"
        if request_id:
            headers["x-request-id"] = request_id
        try:
            resp = http_requests.post(url, timeout=self.timeout_seconds, headers=headers)
            resp.raise_for_status()
        except http_requests.Timeout as exc:
            raise SnapshotCaptureError(f"Remote camera snapshot timed out after {self.timeout_seconds}s: {url}") from exc
        except http_requests.HTTPError as exc:
            code = exc.response.status_code if exc.response is not None else "?"
            raise SnapshotCaptureError(f"Remote camera snapshot HTTP {code}: {url}") from exc
        except http_requests.RequestException as exc:
            raise SnapshotCaptureError(f"Remote camera snapshot unreachable: {exc}") from exc
        ct = (resp.headers.get("content-type") or "").split(";")[0].strip().lower()
        if ct and ct != "image/jpeg":
            raise SnapshotCaptureError(f"Remote camera returned non-JPEG content-type: {ct!r} ({url})")
        if not resp.content:
            raise SnapshotCaptureError("Remote camera returned an empty body")
        return resp.content
