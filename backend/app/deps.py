from __future__ import annotations

from fastapi import HTTPException, Request

from app.container import AppContainer


def get_container(request: Request) -> AppContainer:
    return request.app.state.container


def require_internal_auth(request: Request) -> None:
    """When INTERNAL_API_TOKEN is set, require it for /internal/* (Bearer or X-Internal-Token)."""
    container: AppContainer = request.app.state.container
    token = (container.settings.internal_api_token or "").strip()
    if not token:
        return
    auth = (request.headers.get("authorization") or "").strip()
    hdr = (request.headers.get("x-internal-token") or "").strip()
    bearer_ok = (
        auth.lower().startswith("bearer ")
        and len(auth.split(" ", 1)) > 1
        and auth.split(" ", 1)[1].strip() == token
    )
    if hdr == token or bearer_ok:
        return
    raise HTTPException(status_code=401, detail="Invalid or missing internal token")
