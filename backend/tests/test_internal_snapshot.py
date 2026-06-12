from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

REPO_ROOT = Path(__file__).resolve().parents[2]
TEMPLATES = REPO_ROOT / "templates"


def _make_camera_app(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, **extra_env: str):
    monkeypatch.setenv("RUNTIME_CONFIG_PATH", str(tmp_path / "stream.env"))
    monkeypatch.setenv("PLANT_AI_RUNTIME_DIR", str(tmp_path / "plant-ai"))
    monkeypatch.setenv("CAPTURE_MODE", "opencv")
    monkeypatch.setenv("TEMPLATES_DIR", str(TEMPLATES))
    monkeypatch.setenv("USE_SQLITE_INDEX", "0")
    monkeypatch.setenv("API_TOKEN", "")
    for k, v in extra_env.items():
        monkeypatch.setenv(k, v)
    from app.main_camera import create_app

    return create_app()


def test_internal_snapshot_unauthorized_when_token_configured(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    app = _make_camera_app(monkeypatch, tmp_path, INTERNAL_API_TOKEN="secret-internal")
    with TestClient(app) as client:
        r = client.post("/internal/snapshot")
        assert r.status_code == 401
        r2 = client.post("/internal/snapshot", headers={"X-Internal-Token": "wrong"})
        assert r2.status_code == 401
        r3 = client.post("/internal/snapshot", headers={"Authorization": "Bearer secret-internal"})
        assert r3.status_code in (200, 503)


def test_internal_snapshot_accepts_x_internal_token_header(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    app = _make_camera_app(monkeypatch, tmp_path, INTERNAL_API_TOKEN="hdr-token")
    with TestClient(app) as client:
        r = client.post("/internal/snapshot", headers={"X-Internal-Token": "hdr-token"})
        assert r.status_code in (200, 503)


def test_mutating_auth_does_not_block_internal_when_api_token_set(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """POST /internal/snapshot must not require API_TOKEN; internal uses INTERNAL_API_TOKEN only."""
    app = _make_camera_app(
        monkeypatch,
        tmp_path,
        API_TOKEN="public-api-token",
        INTERNAL_API_TOKEN="internal-only",
    )
    with TestClient(app) as client:
        r = client.post("/internal/snapshot", headers={"Authorization": "Bearer public-api-token"})
        assert r.status_code == 401
        r2 = client.post("/internal/snapshot", headers={"Authorization": "Bearer internal-only"})
        assert r2.status_code in (200, 503)
