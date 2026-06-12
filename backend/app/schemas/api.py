from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class ConfigUpdateBody(BaseModel):
    config: dict[str, Any] = Field(..., description="Camera/stream config keys matching CONFIG_FIELDS")


class PlantAIConfigUpdateBody(BaseModel):
    config: dict[str, Any] = Field(..., description="Plant AI config partial update")
