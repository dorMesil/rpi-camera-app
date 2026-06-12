from __future__ import annotations

import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.container import build_container
from app.logging_config import configure_logging
from app.middleware.auth import MutatingAuthMiddleware
from app.middleware.request_id import RequestLogMiddleware
from app.routers import camera_config, health, internal, plant_ai, service_health, stream, system_status
from app.schemas.errors import error_body
from app.settings import get_settings


@asynccontextmanager
async def lifespan_camera(app: FastAPI):
    settings = get_settings()
    os.environ["LOG_LEVEL"] = settings.log_level
    os.environ["LOG_FORMAT"] = settings.log_format
    configure_logging()
    container = build_container(settings)
    app.state.container = container
    yield
    container.camera.close()


@asynccontextmanager
async def lifespan_plant_ai(app: FastAPI):
    settings = get_settings()
    os.environ["LOG_LEVEL"] = settings.log_level
    os.environ["LOG_FORMAT"] = settings.log_format
    configure_logging()
    container = build_container(settings)
    app.state.container = container
    yield
    container.camera.close()


@asynccontextmanager
async def lifespan_monolith(app: FastAPI):
    settings = get_settings()
    os.environ["LOG_LEVEL"] = settings.log_level
    os.environ["LOG_FORMAT"] = settings.log_format
    configure_logging()
    container = build_container(settings)
    app.state.container = container
    container.plant_ai_scheduler.start()
    yield
    container.plant_ai_scheduler.stop()
    container.camera.close()


def _create_base_app(*, title: str, lifespan) -> FastAPI:
    settings = get_settings()
    application = FastAPI(title=title, version="1.0.0", lifespan=lifespan)

    origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "*").split(",") if o.strip()]
    star = origins == ["*"] or (len(origins) == 1 and origins[0] == "*")
    application.add_middleware(
        CORSMiddleware,
        allow_origins=["*"] if star else origins,
        allow_credentials=not star,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    application.add_middleware(RequestLogMiddleware)
    if settings.api_token:
        application.add_middleware(MutatingAuthMiddleware, api_token=settings.api_token)

    @application.exception_handler(RequestValidationError)
    async def validation_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content=error_body("validation_error", "Request validation failed", {"errors": exc.errors()}),
        )

    return application


def _mount_ui(application: FastAPI) -> None:
    settings = get_settings()
    templates_dir = Path(settings.templates_dir)
    static_dir = settings.static_dir
    if (
        settings.ui_mode.lower() == "react"
        and static_dir
        and static_dir.is_dir()
        and (static_dir / "index.html").exists()
    ):
        application.mount("/assets", StaticFiles(directory=str(static_dir / "assets")), name="assets")

        @application.get("/", response_class=HTMLResponse)
        async def spa_index() -> HTMLResponse:
            return HTMLResponse((static_dir / "index.html").read_text(encoding="utf-8"))

        @application.get("/{spa_path:path}", response_class=HTMLResponse)
        async def spa_fallback(spa_path: str) -> HTMLResponse:
            """Serve the React shell for client-side routes (e.g. /plant-ai/results)."""
            if (
                spa_path == "api"
                or spa_path.startswith("api/")
                or spa_path == "internal"
                or spa_path.startswith("internal/")
                or spa_path == "assets"
                or spa_path.startswith("assets/")
            ):
                raise HTTPException(status_code=404)
            return HTMLResponse((static_dir / "index.html").read_text(encoding="utf-8"))

    else:
        from fastapi.templating import Jinja2Templates

        templates = Jinja2Templates(directory=str(templates_dir))

        @application.get("/", response_class=HTMLResponse)
        async def legacy_index(request: Request) -> HTMLResponse:
            return templates.TemplateResponse(
                "index.html",
                {"request": request},
                headers={
                    "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
                    "Pragma": "no-cache",
                    "Expires": "0",
                },
            )


def create_monolith_app() -> FastAPI:
    application = _create_base_app(title="Raspberry Pi Camera Stream", lifespan=lifespan_monolith)
    application.include_router(health.router)
    application.include_router(stream.router)
    application.include_router(internal.router)
    application.include_router(camera_config.router, prefix="/api/v1")
    application.include_router(camera_config.router, prefix="/api")
    application.include_router(plant_ai.router, prefix="/api/v1")
    application.include_router(plant_ai.router, prefix="/api")
    application.include_router(system_status.router, prefix="/api")
    application.include_router(system_status.router, prefix="/api/v1")
    _mount_ui(application)
    return application


def create_camera_app() -> FastAPI:
    application = _create_base_app(title="Pi Camera Service", lifespan=lifespan_camera)
    application.include_router(health.router)
    application.include_router(stream.router)
    application.include_router(internal.router)
    application.include_router(camera_config.router, prefix="/api/v1")
    application.include_router(camera_config.router, prefix="/api")
    return application


def create_plant_ai_app() -> FastAPI:
    application = _create_base_app(title="Plant AI Service", lifespan=lifespan_plant_ai)
    application.include_router(service_health.router)
    application.include_router(plant_ai.router, prefix="/api/v1")
    application.include_router(plant_ai.router, prefix="/api")
    application.include_router(system_status.router, prefix="/api")
    application.include_router(system_status.router, prefix="/api/v1")
    _mount_ui(application)
    return application
