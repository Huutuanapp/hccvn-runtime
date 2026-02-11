# ============================================
# File: hccvn-runtime/services/gateway-service/app/core/middleware/rate_limit.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): time, typing, fastapi, fastapi.responses, app.core.logging, app.core.config, app.core.telemetry
# Imports (VI): time, typing, fastapi, fastapi.responses, app.core.logging, app.core.config, app.core.telemetry
# Functions (EN): rate_limit_middleware
# Functions (VI): rate_limit_middleware
# Classes (EN): InMemoryRateLimiter
# Classes (VI): InMemoryRateLimiter
# Variables (EN): logger, settings, rate_limiter
# Variables (VI): logger, settings, rate_limiter
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/gateway-service/app/core/middleware/rate_limit.py
"""
Rate Limit Middleware (Gateway – Thin)

Purpose (EN):
- Lightweight in-memory rate limiting to protect gateway.
- Infrastructure protection only (NO security / NO policy).
- Fail-open by design.

Purpose (VI):
- Giới hạn tốc độ bộ nhớ nhẹ để bảo vệ gateway.
- Chỉ bảo vệ hạ tầng (KHÔNG bảo mật / KHÔNG policy).
- Fail-open theo thiết kế.
"""

import time
from typing import Dict, Tuple

from fastapi import Request, Response
from fastapi.responses import JSONResponse

from app.core.logging import get_logger, with_context
from app.core.config import get_settings
from app.core.telemetry import extract_trace_id

logger = get_logger("rate-limit")


class InMemoryRateLimiter:
    """
    EN:
    Simple in-memory rate limiter.
    Key priority:
      1) user_id (if authenticated)
      2) client IP

    VI:
    Rate limiter bộ nhớ đơn giản.
    Ưu tiên key:
      1) user_id (nếu đã xác thực)
      2) IP client
    """

    def __init__(self, requests_per_window: int, window_seconds: int):
        self.requests_per_window = requests_per_window
        self.window_seconds = window_seconds
        # {key: (count, window_start)}
        self.clients: Dict[str, Tuple[int, float]] = {}

    def _get_client_key(self, request: Request) -> str:
        """
        EN: Determine rate-limit key.
        VI: Xác định key cho rate-limit.
        """
        user = getattr(request.state, "user", None)
        if isinstance(user, dict) and user.get("sub"):
            return f"user:{user['sub']}"

        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return f"ip:{forwarded.split(',')[0].strip()}"

        if request.client:
            return f"ip:{request.client.host}"

        return "unknown"

    def _cleanup(self, now: float) -> None:
        expired = [
            key
            for key, (_, start) in self.clients.items()
            if now - start > self.window_seconds
        ]
        for key in expired:
            del self.clients[key]

    def is_allowed(self, request: Request) -> Tuple[bool, int]:
        """
        EN: Check if request is allowed.
        VI: Kiểm tra request có được phép không.

        Returns:
            (allowed, remaining)
        """
        try:
            key = self._get_client_key(request)
            now = time.time()

            # periodic cleanup
            if len(self.clients) % 100 == 0:
                self._cleanup(now)

            if key in self.clients:
                count, start = self.clients[key]

                if now - start > self.window_seconds:
                    self.clients[key] = (1, now)
                    return True, self.requests_per_window - 1

                if count >= self.requests_per_window:
                    return False, 0

                self.clients[key] = (count + 1, start)
                return True, self.requests_per_window - (count + 1)

            self.clients[key] = (1, now)
            return True, self.requests_per_window - 1

        except Exception as exc:
            # Fail-open
            logger.error(
                "rate_limit_error",
                extra={"error": str(exc)},
                exc_info=True,
            )
            return True, self.requests_per_window


# ==========================================================
# GLOBAL LIMITER (CONFIG-DRIVEN)
# ==========================================================

settings = get_settings()

rate_limiter = InMemoryRateLimiter(
    requests_per_window=getattr(settings, "RATE_LIMIT_REQUESTS", 60),
    window_seconds=getattr(settings, "RATE_LIMIT_WINDOW_SECONDS", 60),
)


async def rate_limit_middleware(request: Request, call_next):
    """
    EN: Rate limiting middleware entry.
    VI: Middleware entry cho rate-limit.
    """

    # Skip infra endpoints
    if request.url.path in {"/health", "/ready"}:
        return await call_next(request)

    trace_id = extract_trace_id(request)
    log = with_context(logger, trace_id=trace_id)

    allowed, remaining = rate_limiter.is_allowed(request)

    if not allowed:
        log.warning("rate_limit_exceeded")

        return JSONResponse(
            status_code=429,
            content={
                "error": "rate_limit_exceeded",
                "message": "Too many requests. Please try again later.",
                "retry_after_seconds": rate_limiter.window_seconds,
            },
            headers={
                "Retry-After": str(rate_limiter.window_seconds),
                "X-RateLimit-Limit": str(rate_limiter.requests_per_window),
                "X-RateLimit-Remaining": "0",
            },
        )

    response: Response = await call_next(request)

    response.headers["X-RateLimit-Limit"] = str(rate_limiter.requests_per_window)
    response.headers["X-RateLimit-Remaining"] = str(remaining)

    return response
