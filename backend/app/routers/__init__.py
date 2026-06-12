from fastapi import APIRouter

from . import camera_config, plant_ai


def build_api_v1_router() -> APIRouter:
    r = APIRouter(prefix="/api/v1")
    r.include_router(camera_config.router)
    r.include_router(plant_ai.router)
    return r


__all__ = ["build_api_v1_router", "camera_config", "plant_ai"]
