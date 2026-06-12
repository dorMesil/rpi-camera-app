from __future__ import annotations

from collections.abc import Awaitable, Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from app.schemas.errors import error_body


class MutatingAuthMiddleware(BaseHTTPMiddleware):
    """Require API_TOKEN for mutating methods when API_TOKEN env is set."""

    def __init__(self, app, api_token: str) -> None:
        super().__init__(app)
        self.api_token = api_token

    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        if not self.api_token:
            return await call_next(request)
        # Internal routes use INTERNAL_API_TOKEN via router dependencies, not API_TOKEN.
        if request.url.path.startswith("/internal"):
            return await call_next(request)
        if request.method in ("POST", "PUT", "PATCH", "DELETE"):
            auth = request.headers.get("authorization", "")
            key = request.headers.get("x-api-key", "")
            ok = False
            if key and key == self.api_token:
                ok = True
            elif auth.lower().startswith("bearer ") and auth.split(" ", 1)[1].strip() == self.api_token:
                ok = True
            if not ok:
                from fastapi.responses import JSONResponse

                return JSONResponse(
                    status_code=401,
                    content=error_body("unauthorized", "Invalid or missing API token", {}),
                )
        return await call_next(request)
