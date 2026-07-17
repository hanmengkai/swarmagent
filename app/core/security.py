"""Small, opt-in API-key boundary for stateful HTTP endpoints."""
import hmac
import os

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware


class APIKeyMiddleware(BaseHTTPMiddleware):
    """Protect ``/v1`` when SWARM_API_KEY is configured.

    Keeping the key optional preserves the zero-config localhost experience.
    Deployments binding beyond localhost should always configure it.
    """

    async def dispatch(self, request: Request, call_next):
        expected = os.environ.get("SWARM_API_KEY", "")
        if not expected or not request.url.path.startswith("/v1/"):
            return await call_next(request)

        supplied = request.headers.get("X-API-Key", "")
        authorization = request.headers.get("Authorization", "")
        if not supplied and authorization.startswith("Bearer "):
            supplied = authorization.removeprefix("Bearer ")

        if not supplied or not hmac.compare_digest(supplied, expected):
            return JSONResponse(
                status_code=401,
                content={"detail": "Invalid or missing API key"},
                headers={"WWW-Authenticate": "Bearer"},
            )
        return await call_next(request)
