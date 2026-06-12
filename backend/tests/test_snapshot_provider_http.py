from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest
import requests

from app.exceptions import SnapshotCaptureError
from app.services.snapshot_provider import HttpCameraSnapshotProvider


def test_http_snapshot_returns_bytes_on_success() -> None:
    mock_resp = MagicMock()
    mock_resp.raise_for_status = MagicMock()
    mock_resp.content = b"\xff\xd8\xff\xe0"
    mock_resp.headers = {"content-type": "image/jpeg"}

    with patch("app.services.snapshot_provider.http_requests.post", return_value=mock_resp) as post:
        p = HttpCameraSnapshotProvider(base_url="http://pi:5000", api_token="tok", timeout_seconds=5)
        out = p.capture_snapshot(request_id="req-1")

    assert out == b"\xff\xd8\xff\xe0"
    post.assert_called_once()
    args, kwargs = post.call_args
    assert args[0] == "http://pi:5000/internal/snapshot"
    assert kwargs["timeout"] == 5
    assert kwargs["headers"]["Authorization"] == "Bearer tok"
    assert kwargs["headers"]["x-request-id"] == "req-1"


def test_http_snapshot_raises_on_connection_error() -> None:
    with patch(
        "app.services.snapshot_provider.http_requests.post",
        side_effect=requests.ConnectionError("refused"),
    ):
        p = HttpCameraSnapshotProvider(base_url="http://pi:5000", api_token="", timeout_seconds=2)
        with pytest.raises(SnapshotCaptureError, match="unreachable"):
            p.capture_snapshot()


def test_http_snapshot_raises_on_wrong_content_type() -> None:
    mock_resp = MagicMock()
    mock_resp.raise_for_status = MagicMock()
    mock_resp.content = b"<html></html>"
    mock_resp.headers = {"content-type": "text/html"}

    with patch("app.services.snapshot_provider.http_requests.post", return_value=mock_resp):
        p = HttpCameraSnapshotProvider(base_url="http://pi:5000", api_token="", timeout_seconds=2)
        with pytest.raises(SnapshotCaptureError, match="non-JPEG"):
            p.capture_snapshot()


def test_http_snapshot_accepts_missing_content_type_if_bytes_present() -> None:
    mock_resp = MagicMock()
    mock_resp.raise_for_status = MagicMock()
    mock_resp.content = b"\xff\xd8"
    mock_resp.headers = {}

    with patch("app.services.snapshot_provider.http_requests.post", return_value=mock_resp):
        p = HttpCameraSnapshotProvider(base_url="http://pi:5000", api_token="", timeout_seconds=2)
        assert p.capture_snapshot() == b"\xff\xd8"
