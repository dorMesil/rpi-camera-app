from __future__ import annotations

import logging
import threading
from datetime import date, datetime
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from app.services.plant_ai import PlantAIService
    from app.stores.plant_ai_config import PlantAIConfigStore

logger = logging.getLogger(__name__)


class PlantAIScheduler:
    def __init__(self, plant_ai_svc: PlantAIService, plant_cfg: PlantAIConfigStore) -> None:
        self.service = plant_ai_svc
        self.config = plant_cfg
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self._last_run_date: Optional[date] = None

    def start(self) -> None:
        if self._thread is not None and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._loop, name="plant-ai-scheduler", daemon=True)
        self._thread.start()
        logger.info("Plant AI scheduler started")

    def stop(self) -> None:
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join(timeout=5)
        logger.info("Plant AI scheduler stopped")

    def _loop(self) -> None:
        while not self._stop_event.is_set():
            try:
                cfg = self.config.snapshot()
                if cfg.get("enabled"):
                    now = datetime.now()
                    target_time = cfg.get("daily_run_time", "08:00")
                    current_hm = now.strftime("%H:%M")
                    if current_hm == target_time and self._last_run_date != now.date():
                        self._last_run_date = now.date()
                        logger.info("Plant AI scheduler triggering daily run at %s", current_hm)
                        try:
                            self.service.execute_run(trigger="scheduled")
                        except Exception:
                            logger.exception("Scheduled Plant AI run failed")
            except Exception:
                logger.exception("Plant AI scheduler loop error")
            self._stop_event.wait(timeout=30)
