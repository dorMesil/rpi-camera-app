from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from fastapi.responses import FileResponse, JSONResponse, Response

from app.container import AppContainer
from app.deps import get_container
from app.schemas.api import PlantAIConfigUpdateBody

router = APIRouter(prefix="/plant-ai", tags=["plant-ai"])


@router.get("/config")
def plant_ai_get_config(c: AppContainer = Depends(get_container)) -> dict:
    return {"config": c.plant_ai_config.snapshot()}


@router.post("/config")
def plant_ai_post_config(
    body: PlantAIConfigUpdateBody, c: AppContainer = Depends(get_container)
) -> JSONResponse:
    updated, errors = c.plant_ai_config.update(body.config)
    if errors:
        return JSONResponse(status_code=400, content={"status": "error", "errors": errors})
    return JSONResponse({"status": "ok", "config": updated})


@router.post("/run")
def plant_ai_run(request: Request, c: AppContainer = Depends(get_container)) -> JSONResponse:
    result = c.plant_ai_service.execute_run(
        trigger="manual", request_id=getattr(request.state, "request_id", None)
    )
    # Metadata always includes an `error` key (often None); only treat truthy errors as 409
    # when status is not already "failed" (e.g. concurrent run guard).
    if result.get("error") and result.get("status") != "failed":
        return JSONResponse(status_code=409, content=result)
    status_code = 200 if result.get("status") == "success" else 500
    return JSONResponse(status_code=status_code, content=result)


@router.get("/history")
def plant_ai_history(c: AppContainer = Depends(get_container)) -> dict:
    return {"runs": c.plant_ai_service.get_history()}


@router.get("/history/{run_id}", response_model=None)
def plant_ai_run_detail(run_id: str, c: AppContainer = Depends(get_container)) -> JSONResponse:
    detail = c.plant_ai_service.get_run_detail(run_id)
    if detail is None:
        return JSONResponse(status_code=404, content={"error": "Run not found"})
    return JSONResponse(content=detail)


@router.get("/history/{run_id}/snapshot", response_model=None)
def plant_ai_snapshot(run_id: str, c: AppContainer = Depends(get_container)) -> Response:
    snap = c.plant_ai_service.get_snapshot_path(run_id)
    if snap is None:
        return JSONResponse(status_code=404, content={"error": "Snapshot not found"})
    return FileResponse(snap, media_type="image/jpeg")
