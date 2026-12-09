import json
from pathlib import Path
import time

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware


class RateLimitHTTPMiddleware(BaseHTTPMiddleware):
    """Middleware HTTP que limita la cantidad de solicitudes por segundo por IP."""

    def __init__(self, _app):
        super().__init__(_app)
        self.max_requests = 1
        self.window_seconds = 1
        self.storage_dir = Path(__file__).resolve().parent / "data" / "requests"
        self.storage_dir.mkdir(parents=True, exist_ok=True)

    def _sanitize_ip(self, ip: str) -> str:
        """Limpia las direcciones IP para evitar nombres de archivo inválidos en Windows."""
        return ip.replace(":", "_").replace(".", "_")

    async def dispatch(self, request: Request, call_next):
        # La documentación (Swagger) no cuenta para el límite
        if request.url.path in ("/docs", "/openapi.json", "/favicon.ico"):
            return await call_next(request)

        client_ip = request.client.host if request.client else "unknown"
        safe_ip = self._sanitize_ip(client_ip)
        ip_file = self.storage_dir / f"{safe_ip}.json"

        now = time.time()
        timestamps = []

        if ip_file.exists():
            try:
                content = ip_file.read_text(encoding="utf-8")
                timestamps = json.loads(content)
            except (json.JSONDecodeError, OSError):
                timestamps = []

        recent_timestamps = [
            ts for ts in timestamps if (now - ts) <= self.window_seconds
        ]

        if len(recent_timestamps) >= self.max_requests:
            ip_file.write_text(json.dumps(recent_timestamps), encoding="utf-8")
            return JSONResponse(
                status_code=429,
                content={
                    "detail": f"Too Many Requests: máximo {self.max_requests} solicitudes por segundo."
                },
            )

        recent_timestamps.append(now)
        ip_file.write_text(json.dumps(recent_timestamps), encoding="utf-8")

        response = await call_next(request)
        return response
