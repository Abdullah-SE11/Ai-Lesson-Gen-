from __future__ import annotations

import logging
from typing import Callable

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

from app.auth.firebase import verify_id_token
from app.auth.models import AuthedUser
from app.settings import settings

log = logging.getLogger(__name__)


class FirebaseAuthMiddleware(BaseHTTPMiddleware):
    """
    Verifies Firebase ID tokens (Bearer) and attaches `request.state.user`.

    Public paths can be configured via `public_paths` (exact match) and
    `public_prefixes` (prefix match).
    """

    def __init__(
        self,
        app,
        *,
        public_paths: set[str] | None = None,
        public_prefixes: tuple[str, ...] = (),
    ) -> None:
        super().__init__(app)
        self.public_paths = public_paths or set()
        self.public_prefixes = public_prefixes

    async def dispatch(self, request: Request, call_next: Callable[[Request], Response]) -> Response:
        path = request.url.path
        if path in self.public_paths or any(path.startswith(p) for p in self.public_prefixes):
            return await call_next(request)

        if settings.disable_auth:
            debug_uid = request.headers.get("X-Debug-Uid", "dev-user")
            request.state.user = AuthedUser(uid=debug_uid, email="dev@example.com", name="Dev User")
            return await call_next(request)

        authz = request.headers.get("authorization") or request.headers.get("Authorization")
        if not authz or not authz.lower().startswith("bearer "):
            return Response(status_code=401, content="Unauthorized")

        token = authz.split(" ", 1)[1].strip()
        try:
            decoded = verify_id_token(token)
        except Exception:
            log.info("Firebase token verification failed", exc_info=True)
            return Response(status_code=401, content="Unauthorized")

        request.state.user = AuthedUser(
            uid=str(decoded.get("uid") or decoded.get("sub") or ""),
            email=decoded.get("email"),
            name=decoded.get("name"),
        )
        return await call_next(request)

