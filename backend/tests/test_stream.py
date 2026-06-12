from __future__ import annotations

from fastapi.testclient import TestClient


def test_video_feed_head_returns_cache_headers(client: TestClient) -> None:
    r = client.head("/video_feed")
    assert r.status_code == 200
    assert "no-store" in r.headers.get("cache-control", "").lower()
    assert r.headers.get("x-accel-buffering") == "no"
