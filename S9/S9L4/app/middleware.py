"""Pure ASGI middleware: a request id on every request and response, and the time each request took.

Pure ASGI (not BaseHTTPMiddleware) so streaming responses pass through untouched."""
from __future__ import annotations

import logging
import time
import uuid

log = logging.getLogger("ticket_api")


class RequestContextMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        headers = dict(scope["headers"])
        request_id = headers.get(b"x-request-id", b"").decode() or uuid.uuid4().hex[:12]
        scope.setdefault("state", {})["request_id"] = request_id
        start = time.perf_counter()

        async def send_with_headers(message):
            if message["type"] == "http.response.start":
                ms = (time.perf_counter() - start) * 1000
                message.setdefault("headers", [])
                message["headers"] += [(b"x-request-id", request_id.encode()), (b"x-process-time-ms", f"{ms:.1f}".encode())]
                log.info("%s %s -> %s in %.1f ms [%s]", scope["method"], scope["path"], message["status"], ms, request_id)
            await send(message)

        await self.app(scope, receive, send_with_headers)
