"""MJPEG frame buffer fed by a background capture thread."""

from __future__ import annotations

import threading
import time
from typing import Generator, Optional

from app.services.camera import CameraService
from app.stores.runtime_config import RuntimeConfigStore


class CapturePipeline:
    def __init__(self, camera: CameraService, config_store: RuntimeConfigStore) -> None:
        self.camera = camera
        self.config_store = config_store
        self.latest_frame_lock = threading.Lock()
        self.latest_frame_cond = threading.Condition(self.latest_frame_lock)
        self.latest_jpeg: Optional[bytes] = None
        self.latest_frame_id = 0
        self.capture_thread: Optional[threading.Thread] = None

    def _capture_loop(self) -> None:
        while self.camera.running:
            cfg = self.config_store.snapshot()
            fps = int(cfg["STREAM_FPS"])
            delay = 1.0 / fps
            jpeg_quality = int(cfg["JPEG_QUALITY"])
            retry_delay = float(cfg["RETRY_DELAY_SECONDS"])

            if not self.camera.open():
                time.sleep(retry_delay)
                continue

            jpeg = self.camera.read_jpeg(jpeg_quality=jpeg_quality)
            if jpeg is None:
                time.sleep(retry_delay)
                continue

            with self.latest_frame_cond:
                self.latest_jpeg = jpeg
                self.latest_frame_id += 1
                self.latest_frame_cond.notify_all()

            if cfg["CAPTURE_MODE"] != "rpicam":
                time.sleep(delay)

    def ensure_capture_thread(self) -> None:
        if self.capture_thread is not None and self.capture_thread.is_alive():
            return
        self.capture_thread = threading.Thread(target=self._capture_loop, name="capture-loop", daemon=True)
        self.capture_thread.start()

    def reset_latest_frame(self) -> None:
        with self.latest_frame_cond:
            self.latest_jpeg = None
            self.latest_frame_id = 0
            self.latest_frame_cond.notify_all()

    def iter_mjpeg_frames(self) -> Generator[bytes, None, None]:
        """Synchronous generator for StreamingResponse (uses Condition.wait in thread)."""
        self.ensure_capture_thread()
        last_seen_frame_id = -1
        while self.camera.running:
            with self.latest_frame_cond:
                if self.latest_frame_id == last_seen_frame_id:
                    self.latest_frame_cond.wait(timeout=1.0)
                if self.latest_jpeg is None:
                    continue
                frame_id = self.latest_frame_id
                jpeg = self.latest_jpeg

            if frame_id == last_seen_frame_id:
                continue
            last_seen_frame_id = frame_id
            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n"
                b"Cache-Control: no-store, no-cache, must-revalidate, max-age=0\r\n"
                b"Pragma: no-cache\r\n\r\n" + jpeg + b"\r\n"
            )
