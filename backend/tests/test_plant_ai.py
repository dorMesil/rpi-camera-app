from __future__ import annotations

from unittest.mock import patch

from fastapi.testclient import TestClient


def test_plant_ai_config_get(client: TestClient) -> None:
    r = client.get("/api/plant-ai/config")
    assert r.status_code == 200
    assert "config" in r.json()


def test_plant_ai_history_empty(client: TestClient) -> None:
    r = client.get("/api/plant-ai/history")
    assert r.status_code == 200
    assert r.json() == {"runs": []}


def test_plant_ai_run_success_returns_200_not_409(client: TestClient) -> None:
    """Successful metadata includes error=None; router must not mis-classify as 409."""
    fake = {
        "run_id": "test-run",
        "status": "success",
        "error": None,
        "summary": "ok",
    }
    svc = client.app.state.container.plant_ai_service
    with patch.object(svc, "execute_run", return_value=fake):
        r = client.post("/api/plant-ai/run")
    assert r.status_code == 200
    assert r.json()["status"] == "success"


def test_plant_ai_run_concurrent_returns_409(client: TestClient) -> None:
    fake = {"error": "A run is already in progress", "run_id": "other"}
    svc = client.app.state.container.plant_ai_service
    with patch.object(svc, "execute_run", return_value=fake):
        r = client.post("/api/plant-ai/run")
    assert r.status_code == 409
