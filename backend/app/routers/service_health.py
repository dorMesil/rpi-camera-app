from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> JSONResponse:
    return JSONResponse({"status": "ok", "service": "plant-ai"})


@router.get("/ready")
def ready() -> JSONResponse:
    return JSONResponse({"status": "ready", "service": "plant-ai"})
