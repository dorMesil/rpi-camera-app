from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

REPO_ROOT = Path(__file__).resolve().parents[2]
TEMPLATES = REPO_ROOT / "templates"


@pytest.fixture
def plant_ai_client(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[TestClient]:
    monkeypatch.setenv("RUNTIME_CONFIG_PATH", str(tmp_path / "stream.env"))
    monkeypatch.setenv("PLANT_AI_RUNTIME_DIR", str(tmp_path / "plant-ai"))
    monkeypatch.setenv("CAPTURE_MODE", "opencv")
    monkeypatch.setenv("TEMPLATES_DIR", str(TEMPLATES))
    monkeypatch.setenv("USE_SQLITE_INDEX", "0")
    monkeypatch.setenv("API_TOKEN", "")
    monkeypatch.setenv("SNAPSHOT_SOURCE", "remote")
    monkeypatch.setenv("CAMERA_SERVICE_URL", "http://camera.test:5000")
    monkeypatch.setenv("OLLAMA_BASE_URL", "http://ollama.test:11434")

    try:
        from app.db.session import get_engine

        get_engine.cache_clear()
    except Exception:
        pass

    from app.main_plant_ai import create_app

    app = create_app()
    with TestClient(app) as c:
        yield c


def test_system_status_remote_ok(plant_ai_client: TestClient) -> None:
    def fake_get(url: str, **_kwargs):
        r = MagicMock()
        r.ok = True
        r.status_code = 200
        r.text = '{"status":"ok"}'
        return r

    with patch("app.routers.system_status.http_requests.get", side_effect=fake_get):
        resp = plant_ai_client.get("/api/system/status")
    assert resp.status_code == 200
    body = resp.json()
    assert body["overall_ok"] is True
    assert body["mode"] == "split_client"
    assert body["camera_service"]["ok"] is True
    assert body["ollama"]["ok"] is True


def test_system_status_503_when_ollama_down(plant_ai_client: TestClient) -> None:
    calls: list[str] = []

    def fake_get(url: str, **_kwargs):
        calls.append(url)
        r = MagicMock()
        if "ollama" in url:
            r.ok = False
            r.status_code = 503
            r.text = "down"
        else:
            r.ok = True
            r.status_code = 200
            r.text = "ok"
        return r

    with patch("app.routers.system_status.http_requests.get", side_effect=fake_get):
        resp = plant_ai_client.get("/api/system/status")
    assert resp.status_code == 503
    assert resp.json()["overall_ok"] is False


def test_system_status_v1_path(plant_ai_client: TestClient) -> None:
    with patch("app.routers.system_status.http_requests.get") as g:
        r = MagicMock()
        r.ok = True
        r.status_code = 200
        r.text = "ok"
        g.return_value = r
        resp = plant_ai_client.get("/api/v1/system/status")
    assert resp.status_code == 200


def test_system_status_lite(plant_ai_client: TestClient) -> None:
    r = plant_ai_client.get("/api/system/status-lite")
    assert r.status_code == 200
    assert r.json()["snapshot_source"] == "remote"
