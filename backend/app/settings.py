"""Application settings from environment."""

from __future__ import annotations

import os
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=None, extra="ignore")

    host: str = "0.0.0.0"
    port: int = 5000
    log_level: str = "INFO"
    log_format: str = "text"

    runtime_config_path: Path = Path("/app/runtime/stream.env")
    plant_ai_runtime_dir: Path = Path("/app/runtime/plant-ai")

    ollama_base_url: str = "http://localhost:11434"

    ui_mode: str = "legacy"
    static_dir: Path | None = None

    use_sqlite_index: bool = False
    database_url: str = "sqlite+aiosqlite:////app/runtime/plant-ai/plant_ai.db"

    api_token: str = ""
    internal_api_token: str = ""
    snapshot_source: str = "local"
    camera_service_url: str = "http://127.0.0.1:5000"
    plant_ai_timeout_seconds: int = 15

    templates_dir: str = "templates"

    @field_validator("use_sqlite_index", mode="before")
    @classmethod
    def _coerce_flag(cls, v: object) -> bool:
        if isinstance(v, bool):
            return v
        if v is None:
            return False
        return str(v).lower() in ("1", "true", "yes")

    @field_validator("runtime_config_path", "plant_ai_runtime_dir", mode="before")
    @classmethod
    def _coerce_path(cls, v: object) -> Path:
        if isinstance(v, Path):
            return v
        return Path(str(v))


def get_settings() -> Settings:
    # pydantic-settings reads env (RUNTIME_CONFIG_PATH, PLANT_AI_RUNTIME_DIR, etc.)
    s = Settings()
    static = os.getenv("STATIC_DIR", "")
    if static:
        s.static_dir = Path(static)
    return s


def plant_ai_config_path(settings: Settings | None = None) -> Path:
    s = settings or get_settings()
    return s.plant_ai_runtime_dir / "config.json"


def plant_ai_runs_dir(settings: Settings | None = None) -> Path:
    s = settings or get_settings()
    return s.plant_ai_runtime_dir / "runs"
