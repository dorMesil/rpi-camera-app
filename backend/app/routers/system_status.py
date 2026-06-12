"""Aggregated dependency checks for split-stack operations and monolith observability."""

from __future__ import annotations

import time
from typing import Any

import requests as http_requests
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.container import AppContainer
from app.deps import get_container
from app.health_probe import local_camera_health_payload
from app.settings import Settings, get_settings

router = APIRouter(prefix="/system", tags=["system"])


def _probe_get(url: str, *, timeout: float = 3.0, headers: dict[str, str] | None = None) -> dict[str, Any]:
    t0 = time.perf_counter()
    try:
        r = http_requests.get(url, timeout=timeout, headers=headers or {})
        ms = round((time.perf_counter() - t0) * 1000, 2)
        preview = ""
        try:
            preview = r.text[:300]
        except Exception:
            pass
        ok = r.ok
        out: dict[str, Any] = {
            "ok": ok,
            "status_code": r.status_code,
            "latency_ms": ms,
            "url": url,
        }
        if not ok and preview:
            out["body_preview"] = preview
        return out
    except http_requests.RequestException as exc:
        ms = round((time.perf_counter() - t0) * 1000, 2)
        return {"ok": False, "error": str(exc), "latency_ms": ms, "url": url}


@router.get("/status")
def system_status(c: AppContainer = Depends(get_container)) -> JSONResponse:
    """
    Aggregate health of camera (local or remote Pi), Ollama, and this process.
    Gateway: GET /api/system/status (proxied to Plant AI or monolith).
    """
    settings: Settings = c.settings
    payload: dict[str, Any] = {}

    if settings.snapshot_source.lower() == "remote":
        payload["mode"] = "split_client"
        base = settings.camera_service_url.rstrip("/")
        hdr: dict[str, str] = {}
        if settings.internal_api_token:
            hdr["Authorization"] = f"Bearer {settings.internal_api_token}"
        payload["camera_service"] = _probe_get(f"{base}/health", headers=hdr)
    else:
        payload["mode"] = "monolith"
        body, code = local_camera_health_payload(c)
        payload["camera"] = {**body, "ok": code == 200}

    ollama_base = settings.ollama_base_url.rstrip("/")
    payload["ollama"] = _probe_get(f"{ollama_base}/api/tags")

    cam_ok = (
        payload["camera"]["ok"]
        if payload["mode"] == "monolith"
        else payload["camera_service"]["ok"]
    )
    ollama_ok = bool(payload["ollama"].get("ok"))
    payload["plant_ai"] = {"ok": True, "role": "plant-ai-api"}
    payload["overall_ok"] = bool(cam_ok and ollama_ok)

    status_code = 200 if payload["overall_ok"] else 503
    return JSONResponse(status_code=status_code, content=payload)


@router.get("/status-lite")
def system_status_lite() -> dict[str, Any]:
    """Minimal JSON without probing remotes (fast liveness)."""
    s = get_settings()
    out: dict[str, Any] = {"ok": True, "snapshot_source": s.snapshot_source}
    if s.snapshot_source.lower() == "remote":
        out["camera_service_url_configured"] = bool(s.camera_service_url.strip())
    return out
