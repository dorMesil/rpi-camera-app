from __future__ import annotations

import os
import signal
import threading
import time
from pathlib import Path

import fcntl

from app.container import build_container
from app.logging_config import configure_logging
from app.settings import get_settings


def run_scheduler_worker() -> None:
    settings = get_settings()
    os.environ["LOG_LEVEL"] = settings.log_level
    os.environ["LOG_FORMAT"] = settings.log_format
    configure_logging()
    container = build_container(settings)
    lock_path = Path(os.getenv("SCHEDULER_LOCK_PATH", "/tmp/plant-ai-scheduler.lock"))
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    lock_file = lock_path.open("w", encoding="utf-8")
    try:
        fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        # Another scheduler process is active; exit cleanly.
        return

    stop_event = threading.Event()

    def _handle_signal(*_args):
        stop_event.set()

    signal.signal(signal.SIGINT, _handle_signal)
    signal.signal(signal.SIGTERM, _handle_signal)

    container.plant_ai_scheduler.start()
    try:
        while not stop_event.is_set():
            time.sleep(1)
    finally:
        container.plant_ai_scheduler.stop()
        container.camera.close()
        fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)
        lock_file.close()


if __name__ == "__main__":
    run_scheduler_worker()
