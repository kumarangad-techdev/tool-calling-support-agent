import os
import secrets

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

from mcp_server import http_app


class BearerAuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        expected = os.getenv("MCP_AUTH_TOKEN", "")
        if not expected:
            return JSONResponse(
                {
                    "ok": False,
                    "error_code": "AUTH_CONFIGURATION",
                    "message": "MCP_AUTH_TOKEN is required",
                },
                status_code=500,
            )
        authorization = request.headers.get("Authorization", "")
        scheme, _, token = authorization.partition(" ")
        if scheme.lower() != "bearer" or not secrets.compare_digest(token, expected):
            return JSONResponse(
                {
                    "ok": False,
                    "error_code": "UNAUTHORIZED",
                    "message": "Bearer authentication required",
                },
                status_code=401,
            )
        return await call_next(request)


http_app.add_middleware(BearerAuthMiddleware)
app = http_app
