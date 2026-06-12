from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

REPO_ROOT = Path(__file__).resolve().parents[2]
TEMPLATES = REPO_ROOT / "templates"


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> TestClient:
    monkeypatch.setenv("RUNTIME_CONFIG_PATH", str(tmp_path / "stream.env"))
    monkeypatch.setenv("PLANT_AI_RUNTIME_DIR", str(tmp_path / "plant-ai"))
    monkeypatch.setenv("CAPTURE_MODE", "opencv")
    monkeypatch.setenv("TEMPLATES_DIR", str(TEMPLATES))
    monkeypatch.setenv("USE_SQLITE_INDEX", "0")
    monkeypatch.setenv("API_TOKEN", "")

    try:
        from app.db.session import get_engine

        get_engine.cache_clear()
    except Exception:
        pass

    from app.main import create_app

    app = create_app()
    with TestClient(app) as c:
        yield c
