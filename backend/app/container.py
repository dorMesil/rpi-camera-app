from __future__ import annotations

from dataclasses import dataclass

from app.capture_pipeline import CapturePipeline
from app.db.index_repository import PlantAIRunIndexRepository
from app.services.camera import CameraService
from app.services.plant_ai import PlantAIService
from app.services.scheduler import PlantAIScheduler
from app.services.snapshot_provider import (
    HttpCameraSnapshotProvider,
    LocalCameraSnapshotProvider,
    SnapshotProvider,
)
from app.settings import Settings, plant_ai_config_path, plant_ai_runs_dir
from app.stores.plant_ai_config import PlantAIConfigStore
from app.stores.runtime_config import RuntimeConfigStore


@dataclass
class AppContainer:
    settings: Settings
    config_store: RuntimeConfigStore
    camera: CameraService
    pipeline: CapturePipeline
    plant_ai_config: PlantAIConfigStore
    plant_ai_service: PlantAIService
    plant_ai_scheduler: PlantAIScheduler
    run_index: PlantAIRunIndexRepository | None


def build_container(settings: Settings) -> AppContainer:
    config_store = RuntimeConfigStore(settings.runtime_config_path)
    camera = CameraService(get_config=config_store.snapshot)
    pipeline = CapturePipeline(camera, config_store)
    plant_cfg = PlantAIConfigStore(plant_ai_config_path(settings))

    run_index: PlantAIRunIndexRepository | None = None
    if settings.use_sqlite_index:
        from app.db.session import ensure_parent_dir_for_sqlite, get_session_factory

        ensure_parent_dir_for_sqlite(settings.database_url)
        factory = get_session_factory(settings.database_url)
        run_index = PlantAIRunIndexRepository(factory)

    snapshot_provider = _build_snapshot_provider(settings, camera, config_store)
    plant_ai = PlantAIService(
        plant_cfg,
        snapshot_provider,
        plant_ai_runs_dir(settings),
        index_repo=run_index,
    )
    scheduler = PlantAIScheduler(plant_ai, plant_cfg)
    return AppContainer(
        settings=settings,
        config_store=config_store,
        camera=camera,
        pipeline=pipeline,
        plant_ai_config=plant_cfg,
        plant_ai_service=plant_ai,
        plant_ai_scheduler=scheduler,
        run_index=run_index,
    )


def _build_snapshot_provider(
    settings: Settings, camera: CameraService, config_store: RuntimeConfigStore
) -> SnapshotProvider:
    if settings.snapshot_source.lower() == "remote":
        return HttpCameraSnapshotProvider(
            base_url=settings.camera_service_url,
            api_token=settings.internal_api_token,
            timeout_seconds=settings.plant_ai_timeout_seconds,
        )
    return LocalCameraSnapshotProvider(camera=camera, cam_config=config_store.snapshot)
