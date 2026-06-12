from __future__ import annotations

import logging
import os
import threading
from pathlib import Path
from typing import Any

from app.constants import CONFIG_FIELDS, _parse_env_file, _validate_config_value

logger = logging.getLogger(__name__)


class RuntimeConfigStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.lock = threading.Lock()
        self.values: dict[str, Any] = {}
        self.reload()

    def reload(self) -> None:
        with self.lock:
            merged = {k: v["default"] for k, v in CONFIG_FIELDS.items()}
            file_values = _parse_env_file(self.path)
            if "CAMERA_RESOLUTION" not in file_values and "CAMERA_WIDTH" in file_values and "CAMERA_HEIGHT" in file_values:
                try:
                    from app.constants import RESOLUTION_PRESETS

                    cand = f"{int(file_values['CAMERA_WIDTH'].strip())}x{int(file_values['CAMERA_HEIGHT'].strip())}"
                    if cand in RESOLUTION_PRESETS:
                        file_values["CAMERA_RESOLUTION"] = cand
                except (ValueError, KeyError, AttributeError):
                    pass
            for key in CONFIG_FIELDS:
                if key in file_values:
                    parsed, err = _validate_config_value(key, file_values[key])
                    if err is None:
                        merged[key] = parsed
            for key in CONFIG_FIELDS:
                if key in os.environ:
                    parsed, err = _validate_config_value(key, os.environ[key])
                    if err is None:
                        merged[key] = parsed
            self.values = merged

    def snapshot(self) -> dict[str, Any]:
        with self.lock:
            return dict(self.values)

    def update_and_persist(self, updates: dict[str, Any]) -> tuple[dict[str, Any] | None, dict[str, str]]:
        errors: dict[str, str] = {}
        normalized: dict[str, Any] = {}
        for key, value in updates.items():
            if key not in CONFIG_FIELDS:
                errors[key] = "Unknown setting"
                continue
            parsed, err = _validate_config_value(key, value)
            if err is not None:
                errors[key] = err
                continue
            normalized[key] = parsed
        if errors:
            return None, errors

        with self.lock:
            self.values.update(normalized)
            self.path.parent.mkdir(parents=True, exist_ok=True)
            lines = [f"{key}={'' if self.values[key] is None else self.values[key]}" for key in sorted(CONFIG_FIELDS)]
            self.path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            return dict(self.values), {}
