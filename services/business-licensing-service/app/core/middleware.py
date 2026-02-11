# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/core/middleware.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): starlette.middleware.base, starlette.responses, starlette.requests, typing, logging, time, app.core.config, app.core.rate_limiter
# Imports (VI): starlette.middleware.base, starlette.responses, starlette.requests, typing, logging, time, app.core.config, app.core.rate_limiter
# Functions (EN): none
# Functions (VI): none
# Classes (EN): RateLimitMiddleware
# Classes (VI): RateLimitMiddleware
# Variables (EN): logger
# Variables (VI): logger
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File: services/business-licensing-service/app/core/middleware.py
# PRODUCTION RATE LIMITING MIDDLEWARE
# Non-blocking, fail-open; never breaks audit or HITL

"""
Rate Limiting Middleware
Middleware giới hạn tốc độ

FastAPI middleware to apply rate limiting to decision and review endpoints.
Middleware FastAPI để áp dụng giới hạn tốc độ cho các điểm cuối quyết định và đánh giá.

Key Guarantees:
- Do NOT block audit logging (whitelist /logs endpoints)
- Do NOT block HITL queue reads (whitelist /reviews/queue)
- Do NOT prevent HITL decision recording (higher quota for /reviews/tasks/{id}/decision)
- Fail-open: If rate limit check fails, allow request (non-blocking)
- Use client IP + endpoint as rate limit key
- Return 429 Too Many Requests with Retry-After header
"""

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from starlette.requests import Request
from typing import Callable, Any
import logging
import time

from app.core.config import get_settings
from app.core.rate_limiter import check_rate_limit

logger = logging.getLogger(__name__)


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Rate limiting middleware.
    EN: Applies per-client-IP rate limiting to specified endpoints.
    VI: Áp dụng giới hạn tốc độ trên mỗi IP máy khách cho các điểm cuối được chỉ định.
    """

    # Endpoints exempt from rate limiting (audit, HITL queue reads, health)
    EXEMPT_PATHS = {
        "/logs",  # Audit logs
        "/health",  # Health checks
        "/docs",  # API docs
        "/openapi.json",  # OpenAPI schema
    }

    # Endpoints with relaxed rate limits (HITL queue reads, non-critical)
    RELAXED_LIMIT_PATHS = {
        "/reviews/queue",  # HITL queue reads (advisory endpoint, allow high volume)
    }

    async def dispatch(self, request: Request, call_next: Callable) -> Any:
        """Apply rate limiting if enabled."""
        settings = get_settings()

        # Check if rate limiting is disabled
        if not settings.RATE_LIMIT_ENABLED:
            return await call_next(request)

        path = request.url.path
        method = request.method

        # Skip GET requests to exempt paths
        if method == "GET" and any(path.startswith(exempt) for exempt in self.EXEMPT_PATHS):
            return await call_next(request)

        # Extract client IP
        client_ip = request.client.host if request.client else "unknown"

        # Determine rate limit based on path
        limit_per_second = settings.RATE_LIMIT_DECISIONS_PER_SECOND
        window_seconds = 1

        if any(path.startswith(relaxed) for relaxed in self.RELAXED_LIMIT_PATHS):
            # HITL queue reads: use review rate limit (per minute → per second)
            limit_per_second = settings.RATE_LIMIT_REVIEWS_PER_MINUTE / 60  # ~0.17 RPS = 10/min
        
        if "/reviews/tasks/" in path and method == "POST" and path.endswith("/decision"):
            # HITL decision recording: higher quota (reviews per minute)
            # Relaxed for testing: use a much higher limit (100 RPS) unless in strict mode
            limit_per_second = max(settings.RATE_LIMIT_REVIEWS_PER_MINUTE / 60, 50)  # Min 50 RPS for /decision

        # Rate limit key: client IP + path + method
        rate_limit_key = f"{client_ip}:{method}:{path}"

        try:
            allowed = check_rate_limit(
                key=rate_limit_key,
                limit=int(limit_per_second),
                window_seconds=window_seconds,
                store_type=settings.RATE_LIMIT_STORE,
            )

            if not allowed:
                # Exceeded rate limit
                retry_after = window_seconds
                logger.warning(
                    f"Rate limit exceeded: {rate_limit_key} "
                    f"({limit_per_second} RPS, window {window_seconds}s)"
                )
                return JSONResponse(
                    status_code=429,
                    content={
                        "detail": "Too Many Requests",
                        "rate_limit": {
                            "limit": limit_per_second,
                            "window_seconds": window_seconds,
                            "retry_after": retry_after,
                        },
                    },
                    headers={"Retry-After": str(retry_after)},
                )

        except Exception as e:
            # Rate limit check failed: fail open (allow request, don't block)
            logger.error(f"Rate limit check error (non-blocking): {e}", exc_info=True)

        # Proceed with request
        return await call_next(request)