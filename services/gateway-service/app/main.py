# ============================================
# File: hccvn-runtime/services/gateway-service/app/main.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): time, contextlib, typing, httpx, fastapi, fastapi.responses, fastapi.middleware.cors, fastapi.middleware.trustedhost, prometheus_fastapi_instrumentator, app.core.config, app.core.logging, app.core.http_security, app.core.middleware.governance, app.core.middleware.rate_limit, app.api.proxy_routes, app.api.explain_routes, app.api.auth_routes, app.api.ingestion_routes
# Imports (VI): time, contextlib, typing, httpx, fastapi, fastapi.responses, fastapi.middleware.cors, fastapi.middleware.trustedhost, prometheus_fastapi_instrumentator, app.core.config, app.core.logging, app.core.http_security, app.core.middleware.governance, app.core.middleware.rate_limit, app.api.proxy_routes, app.api.explain_routes, app.api.auth_routes, app.api.ingestion_routes
# Functions (EN): lifespan, origin_host_guard, request_logging_middleware, root, health, readiness
# Functions (VI): lifespan, origin_host_guard, request_logging_middleware, root, health, readiness
# Classes (EN): none
# Classes (VI): none
# Variables (EN): settings, base_logger, Instrumentator, app
# Variables (VI): settings, base_logger, Instrumentator, app
# ============================================
# File: services/gateway-service/app/main.py
# EN: Gateway service entrypoint and proxy routing
# VI: Điểm vào gateway và định tuyến proxy
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""

import time
from contextlib import asynccontextmanager
from typing import Dict

import httpx
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
import prometheus_fastapi_instrumentator as pfi  # type: ignore

# ==========================================================
# CORE
# ==========================================================
from app.core.config import get_settings
from app.core.logging import (
    get_logger,
    with_context,
    generate_request_id,
)
from app.core.http_security import apply_security_headers

# ==========================================================
# MIDDLEWARE
# ==========================================================
from app.core.middleware.governance import GovernanceMiddleware
from app.core.middleware.rate_limit import rate_limit_middleware

# ==========================================================
# ROUTERS
# ==========================================================
from app.api.proxy_routes import (
    router as proxy_router,
    procedures_router,
    intake_router,
)
from app.api.explain_routes import router as explain_router
from app.api.auth_routes import router as auth_router
from app.api.ingestion_routes import router as ingestion_router

settings = get_settings()
base_logger = get_logger("gateway-service")
Instrumentator = pfi.Instrumentator


# ==========================================================
# LIFESPAN (SHARED RESOURCES)
# ==========================================================
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    EN:
    - Setup OpenTelemetry tracing.
    - Create shared Async HTTP client.

    VI:
    - Khởi tạo HTTP client dùng chung cho toàn gateway.
    """
    # Note: OpenTelemetry setup is optional; skipping for now

    try:
        app.state.http_client = httpx.AsyncClient(
            timeout=settings.REQUEST_TIMEOUT_SECONDS
        )

        base_logger.info(
            "gateway_lifespan_start",
            extra={
                "service": "gateway-service",
                "env": settings.ENV,
                "version": settings.APP_VERSION,
            },
        )
    except Exception as exc:
        base_logger.error(
            "❌ Gateway startup failed - service will not start",
            exc_info=True,
            extra={
                "service": "gateway-service",
                "env": settings.ENV,
                "error_type": type(exc).__name__
            }
        )
        # Fail-fast so the service does not start in a broken state.
        raise exc

    yield

    await app.state.http_client.aclose()
    base_logger.info(
        "gateway_lifespan_stop",
        extra={"service": "gateway-service"},
    )


# ==========================================================
# FASTAPI APPLICATION
# ==========================================================
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Gateway for HCCVN-AI services",
    openapi_url=None if settings.ENV == "production" else "/openapi.json",
    docs_url=None if settings.ENV == "production" else "/docs",
    redoc_url=None if settings.ENV == "production" else "/redoc",
    lifespan=lifespan,
)


@app.middleware("http")
async def origin_host_guard(request: Request, call_next):
    if settings.ENV == "production" and request.url.path.startswith("/api/"):
        if not request.headers.get("host"):
            return JSONResponse(
                status_code=400,
                content={"detail": "Missing Host header"},
            )
        if not request.headers.get("origin"):
            return JSONResponse(
                status_code=403,
                content={"detail": "Missing Origin header"},
            )
    return await call_next(request)


# ==========================================================
# ROUTERS (REGISTER IMMEDIATELY AFTER APP CREATION)
# ==========================================================
# Authentication proxy must be first for /api/auth/* routes.
app.include_router(auth_router)
app.include_router(proxy_router)
app.include_router(procedures_router)
app.include_router(intake_router)
app.include_router(explain_router)
app.include_router(ingestion_router)


# ==========================================================
# MIDDLEWARE ORDER (ABSOLUTELY CRITICAL)
# ==========================================================

# 1️⃣ Zero-Trust Governance (JWT + Policy)
app.add_middleware(GovernanceMiddleware)

# 2️⃣ Immutable Audit (event-based, after identity is known)

# 3️⃣ CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=[
        "Content-Type",
        "Authorization",
        "X-Role",
        "X-User-Id",
        "X-Request-Id",
        "Accept",
        "Origin",
    ],
    expose_headers=["Content-Length", "X-Request-Id"],
)

# 4️⃣ Trusted proxy headers (Cloudflare / Nginx)
if settings.TRUST_PROXY_HEADERS:
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["*"],
    )

# 5️⃣ Rate limiting (fail-open)
app.middleware("http")(rate_limit_middleware)


# ==========================================================
# OBSERVABILITY (PROMETHEUS)
# ==========================================================
Instrumentator(
    excluded_handlers=["/health", "/ready", "/metrics"],
).instrument(app).expose(
    app,
    endpoint="/metrics",
    include_in_schema=False,
)


# ==========================================================
# REQUEST / RESPONSE LOGGING (TRACE-CORRELATED)
# ==========================================================
@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    request_id = request.headers.get("X-Request-Id") or generate_request_id()
    start = time.time()

    client_ip = request.headers.get(
        "X-Forwarded-For",
        request.client.host if request.client else "unknown",
    ).split(",")[0].strip()

    log = with_context(
        base_logger,
        request_id=request_id,
        method=request.method,
        path=request.url.path,
        client_ip=client_ip,
        env=settings.ENV,
    )

    try:
        response = await call_next(request)
        duration_ms = round((time.time() - start) * 1000, 2)

        log.info(
            "request_completed",
            extra={
                "status_code": response.status_code,
                "duration_ms": duration_ms,
            },
        )

        response.headers["X-Request-Id"] = request_id
        return apply_security_headers(response)

    except Exception:
        duration_ms = round((time.time() - start) * 1000, 2)
        log.error(
            "request_failed",
            extra={"duration_ms": duration_ms},
            exc_info=True,
        )
        raise


# ==========================================================
# HEALTH / READY / ROOT
# ==========================================================
@app.get("/", include_in_schema=False)
async def root() -> Dict[str, str]:
    """
    EN: Root endpoint - public access for service info
    VI: Endpoint gốc - truy cập công khai cho thông tin dịch vụ
    """
    return {
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "operational",
        "env": settings.ENV,
    }


@app.get("/health", include_in_schema=False)
async def health() -> Dict[str, str]:
    """
    EN: Liveness probe - returns 200 if process is running
    VI: Probe sống - trả về 200 nếu tiến trình đang chạy
    """
    return {"status": "healthy", "service": "gateway-service"}


@app.get("/ready", include_in_schema=False)
async def readiness() -> Dict[str, str]:
    """
    EN: Readiness probe - verifies HTTP client is available
    VI: Probe sẵn sàng - xác minh HTTP client khả dụng
    """
    if not hasattr(app.state, "http_client") or app.state.http_client is None:
        base_logger.error(
            "Readiness check failed: HTTP client not initialized"
        )
        raise HTTPException(
            status_code=503,
            detail="Service not ready: HTTP client unavailable"
        )
    return {"status": "ready", "service": "gateway-service"}
