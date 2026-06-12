from __future__ import annotations

import logging
import os
import select
import shutil
import subprocess
import threading
import time
from typing import Any, Callable, Optional

import cv2
import numpy as np

from app.constants import (
    _build_rpicam_vid_command,
    _camera_dimensions,
    running_on_wsl,
)

logger = logging.getLogger(__name__)


class CameraService:
    def __init__(self, get_config: Callable[[], dict[str, Any]]) -> None:
        self.get_config = get_config
        self.capture: Optional[cv2.VideoCapture] = None
        self.lock = threading.Lock()
        self.running = True
        self.is_wsl = running_on_wsl()
        self.rpicam_proc: Optional[subprocess.Popen[bytes]] = None
        self.rpicam_buffer = bytearray()

    def _resolve_backend(self, backend_name: str) -> int:
        backend_map = {
            "auto": cv2.CAP_ANY,
            "any": cv2.CAP_ANY,
            "v4l2": cv2.CAP_V4L2,
            "dshow": cv2.CAP_DSHOW,
            "msmf": cv2.CAP_MSMF,
            "ffmpeg": cv2.CAP_FFMPEG,
            "gstreamer": cv2.CAP_GSTREAMER,
        }
        return backend_map.get(backend_name, cv2.CAP_ANY)

    def _resolve_source(self, source_value: str | None, camera_index: int) -> str | int:
        if source_value:
            source = source_value.strip()
            if source.isdigit():
                return int(source)
            return source

        if self.is_wsl and os.path.exists("/dev/video0"):
            return "/dev/video0"
        return camera_index

    def open(self) -> bool:
        with self.lock:
            cfg = self.get_config()
            capture_mode = cfg["CAPTURE_MODE"]

            if capture_mode == "rpicam":
                # Stream uses rpicam-vid; health/open must match that binary.
                if not shutil.which("rpicam-vid"):
                    logger.error("rpicam-vid not found in PATH (install rpicam-apps-core)")
                    return False
                if self.rpicam_proc is None or self.rpicam_proc.poll() is not None:
                    self.rpicam_buffer.clear()
                    cmd = _build_rpicam_vid_command(cfg)
                    logger.info("Starting continuous rpicam-vid pipeline: %s", " ".join(cmd))
                    self.rpicam_proc = subprocess.Popen(
                        cmd,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.DEVNULL,
                        bufsize=0,
                    )
                logger.info("Using continuous rpicam-vid capture")
                return True

            if self.capture is not None and self.capture.isOpened():
                return True

            source = self._resolve_source(cfg["CAMERA_SOURCE"], cfg["CAMERA_INDEX"])
            backend_name = cfg["CAMERA_BACKEND"]
            backend = self._resolve_backend(backend_name)
            logger.info(
                "Opening camera source=%s backend=%s (wsl=%s)",
                source,
                backend_name,
                self.is_wsl,
            )
            self.capture = cv2.VideoCapture(source, backend)
            if not self.capture.isOpened():
                logger.error("Failed to open camera source=%s backend=%s", source, backend_name)
                if self.capture is not None:
                    self.capture.release()
                self.capture = None
                return False

            width, height = _camera_dimensions(cfg)
            self.capture.set(cv2.CAP_PROP_FRAME_WIDTH, width)
            self.capture.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
            actual_w = self.capture.get(cv2.CAP_PROP_FRAME_WIDTH)
            actual_h = self.capture.get(cv2.CAP_PROP_FRAME_HEIGHT)
            logger.info(
                "Camera geometry %sx%s (driver reports %.0fx%.0f)",
                width,
                height,
                actual_w,
                actual_h,
            )

            if self.capture.set(cv2.CAP_PROP_BUFFERSIZE, cfg["CAMERA_BUFFER_SIZE"]):
                logger.info("Requested camera buffer size=%s", cfg["CAMERA_BUFFER_SIZE"])
            else:
                logger.info("Camera backend does not support CAP_PROP_BUFFERSIZE")
            return True

    def _extract_latest_jpeg_from_buffer(self) -> Optional[bytes]:
        buffer_bytes = bytes(self.rpicam_buffer)
        end = buffer_bytes.rfind(b"\xff\xd9")
        if end == -1:
            return None
        start = buffer_bytes.rfind(b"\xff\xd8", 0, end)
        if start == -1:
            return None
        jpeg = buffer_bytes[start : end + 2]
        self.rpicam_buffer = bytearray(buffer_bytes[end + 2 :])
        return jpeg

    def _read_jpeg_rpicam(self, _: int) -> Optional[bytes]:
        cfg = self.get_config()
        if self.rpicam_proc is None or self.rpicam_proc.poll() is not None or self.rpicam_proc.stdout is None:
            logger.warning("rpicam pipeline is not running")
            return None

        deadline = time.monotonic() + float(cfg["RPICAM_FRAME_TIMEOUT_SECONDS"])
        while time.monotonic() < deadline:
            jpeg = self._extract_latest_jpeg_from_buffer()
            if jpeg is not None:
                return jpeg

            remaining = max(0.0, deadline - time.monotonic())
            readable, _, _ = select.select([self.rpicam_proc.stdout], [], [], remaining)
            if not readable:
                break
            chunk = self.rpicam_proc.stdout.read(int(cfg["RPICAM_CHUNK_SIZE"]))
            if not chunk:
                logger.warning("rpicam pipeline ended")
                return None
            self.rpicam_buffer.extend(chunk)
            if len(self.rpicam_buffer) > int(cfg["RPICAM_MAX_BUFFER_BYTES"]):
                self.rpicam_buffer = self.rpicam_buffer[-int(cfg["RPICAM_MAX_BUFFER_BYTES"]) :]

        return self._extract_latest_jpeg_from_buffer()

    def _rotate_frame(self, frame: np.ndarray, rotate_steps: int) -> np.ndarray:
        steps = rotate_steps % 4
        if steps == 1:
            return cv2.rotate(frame, cv2.ROTATE_90_CLOCKWISE)
        if steps == 2:
            return cv2.rotate(frame, cv2.ROTATE_180)
        if steps == 3:
            return cv2.rotate(frame, cv2.ROTATE_90_COUNTERCLOCKWISE)
        return frame

    def _apply_fov_crop(self, frame: np.ndarray, fov_mode: str) -> np.ndarray:
        crop_ratio_map = {
            "wide": 1.0,
            "medium": 0.85,
            "narrow": 0.7,
        }
        ratio = crop_ratio_map.get(fov_mode, 1.0)
        if ratio >= 1.0:
            return frame
        height, width = frame.shape[:2]
        crop_w = int(width * ratio)
        crop_h = int(height * ratio)
        x0 = max(0, (width - crop_w) // 2)
        y0 = max(0, (height - crop_h) // 2)
        cropped = frame[y0 : y0 + crop_h, x0 : x0 + crop_w]
        return cv2.resize(cropped, (width, height), interpolation=cv2.INTER_LINEAR)

    def _rotate_jpeg_bytes(self, jpeg: bytes, rotate_steps: int, jpeg_quality: int) -> Optional[bytes]:
        cfg = self.get_config()
        fov_mode = str(cfg["FOV_MODE"])
        if rotate_steps % 4 == 0 and fov_mode == "wide":
            return jpeg
        frame = cv2.imdecode(np.frombuffer(jpeg, dtype=np.uint8), cv2.IMREAD_COLOR)
        if frame is None:
            logger.warning("Failed to decode JPEG for rotation")
            return None
        frame = self._apply_fov_crop(frame, fov_mode)
        frame = self._rotate_frame(frame, rotate_steps)
        encode_ok, buffer = cv2.imencode(
            ".jpg",
            frame,
            [int(cv2.IMWRITE_JPEG_QUALITY), jpeg_quality],
        )
        if not encode_ok:
            logger.warning("Failed to encode rotated JPEG")
            return None
        return buffer.tobytes()

    def read_jpeg(self, jpeg_quality: int) -> Optional[bytes]:
        with self.lock:
            cfg = self.get_config()
            capture_mode = cfg["CAPTURE_MODE"]
            rotate_steps = int(cfg["ROTATE_90_STEPS"])
            if capture_mode == "rpicam":
                jpeg = self._read_jpeg_rpicam(jpeg_quality)
                if jpeg is None:
                    return None
                return self._rotate_jpeg_bytes(jpeg, rotate_steps, jpeg_quality)

            if self.capture is None or not self.capture.isOpened():
                return None

            frame_drain_count = int(cfg["FRAME_DRAIN_COUNT"])
            for _ in range(frame_drain_count):
                if not self.capture.grab():
                    break

            ok, frame = self.capture.read()
            if not ok or frame is None:
                logger.warning("Camera frame read failed")
                return None

            frame = self._apply_fov_crop(frame, str(cfg["FOV_MODE"]))
            frame = self._rotate_frame(frame, rotate_steps)
            encode_ok, buffer = cv2.imencode(
                ".jpg",
                frame,
                [int(cv2.IMWRITE_JPEG_QUALITY), jpeg_quality],
            )
            if not encode_ok:
                logger.warning("JPEG encoding failed")
                return None
            return buffer.tobytes()

    def restart_stream(self) -> None:
        with self.lock:
            if self.rpicam_proc is not None:
                self.rpicam_proc.terminate()
                try:
                    self.rpicam_proc.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    self.rpicam_proc.kill()
                self.rpicam_proc = None
                self.rpicam_buffer.clear()
            if self.capture is not None:
                self.capture.release()
                self.capture = None

    def close(self) -> None:
        with self.lock:
            self.running = False
            if self.rpicam_proc is not None:
                logger.info("Stopping rpicam pipeline")
                self.rpicam_proc.terminate()
                try:
                    self.rpicam_proc.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    self.rpicam_proc.kill()
                self.rpicam_proc = None
                self.rpicam_buffer.clear()
            if self.capture is not None:
                logger.info("Releasing camera")
                self.capture.release()
                self.capture = None
