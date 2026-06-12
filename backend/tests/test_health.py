from __future__ import annotations

from fastapi.testclient import TestClient


def test_health_returns_json(client: TestClient) -> None:
    r = client.get("/health")
    assert r.status_code in (200, 503)
    data = r.json()
    assert "status" in data


def test_ready_returns_json(client: TestClient) -> None:
    r = client.get("/ready")
    assert r.status_code in (200, 503)
