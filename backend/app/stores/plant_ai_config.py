from __future__ import annotations

import json
import logging
import threading
from pathlib import Path
from typing import Any

from app.constants import PLANT_AI_DEFAULT_CONFIG, PLANT_AI_PROMPTS

logger = logging.getLogger(__name__)


class PlantAIConfigStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.lock = threading.Lock()
        self.values: dict[str, Any] = dict(PLANT_AI_DEFAULT_CONFIG)
        self._load()

    def _load(self) -> None:
        if not self.path.exists():
            return
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            for key in PLANT_AI_DEFAULT_CONFIG:
                if key in raw:
                    self.values[key] = raw[key]
        except (json.JSONDecodeError, OSError) as exc:
            logger.warning("Failed to load Plant AI config: %s", exc)

    def snapshot(self) -> dict[str, Any]:
        with self.lock:
            return dict(self.values)

    def update(self, updates: dict[str, Any]) -> tuple[dict[str, Any], dict[str, str]]:
        errors: dict[str, str] = {}
        normalized: dict[str, Any] = {}
        for key, value in updates.items():
            if key not in PLANT_AI_DEFAULT_CONFIG:
                errors[key] = f"Unknown Plant AI setting: {key}"
                continue
            if key == "enabled":
                if isinstance(value, bool):
                    normalized[key] = value
                elif str(value).lower() in ("true", "1", "yes"):
                    normalized[key] = True
                elif str(value).lower() in ("false", "0", "no"):
                    normalized[key] = False
                else:
                    errors[key] = "enabled must be true or false"
                continue
            if key == "daily_run_time":
                try:
                    parts = str(value).strip().split(":")
                    h, m = int(parts[0]), int(parts[1])
                    if not (0 <= h <= 23 and 0 <= m <= 59):
                        raise ValueError
                    normalized[key] = f"{h:02d}:{m:02d}"
                except (ValueError, IndexError):
                    errors[key] = "daily_run_time must be HH:MM (00:00-23:59)"
                continue
            if key == "model":
                v = str(value).strip()
                if not v:
                    errors[key] = "model cannot be empty"
                else:
                    normalized[key] = v
                continue
            if key == "ollama_url":
                v = str(value).strip()
                if not v:
                    errors[key] = "ollama_url cannot be empty"
                else:
                    normalized[key] = v.rstrip("/")
                continue
            if key == "prompt_template_version":
                v = str(value).strip()
                if v not in PLANT_AI_PROMPTS:
                    errors[key] = f"Unknown prompt version; available: {', '.join(PLANT_AI_PROMPTS)}"
                else:
                    normalized[key] = v
                continue
        if errors:
            return {}, errors
        with self.lock:
            self.values.update(normalized)
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps(self.values, indent=2) + "\n", encoding="utf-8")
            return dict(self.values), {}
