from __future__ import annotations

from fastapi.testclient import TestClient


def test_get_config_legacy(client: TestClient) -> None:
    r = client.get("/api/config")
    assert r.status_code == 200
    body = r.json()
    assert "config" in body
    assert body["config"]["CAPTURE_MODE"] == "opencv"


def test_get_config_v1(client: TestClient) -> None:
    r = client.get("/api/v1/config")
    assert r.status_code == 200
    assert "config" in r.json()
