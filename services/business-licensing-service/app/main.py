# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/main.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): importlib, time, fastapi, fastapi.responses, prometheus_client, app.api, app.api.v1, app.api.v1.case_routes, app.api.v1.routers, app.core.config, app.core.logging, app.core.middleware, app.core.db.database
# Imports (VI): importlib, time, fastapi, fastapi.responses, prometheus_client, app.api, app.api.v1, app.api.v1.case_routes, app.api.v1.routers, app.core.config, app.core.logging, app.core.middleware, app.core.db.database
# Functions (EN): _register_schema_models, init_schema, log_request_middleware, root, health, readiness, metrics, startup_event, shutdown_event
# Functions (VI): _register_schema_models, init_schema, log_request_middleware, root, health, readiness, metrics, startup_event, shutdown_event
# Classes (EN): none
# Classes (VI): none
# Variables (EN): settings, logger, app
# Variables (VI): settings, logger, app
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md

File Path: services/business-licensing-service/app/main.py

Purpose (EN):
FastAPI entrypoint for the Business Licensing Service exposing core procedure
routes and health endpoints.

Purpose (VI):
Diem vao FastAPI cho Dich vu Cap phep Kinh doanh, cong bo tuyen thu tuc chinh
va endpoint suc khoe.
"""

import importlib
import time

from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

from app.api import procedure_routes, review_routes
from app.api.v1 import ai_teaching
from app.api.v1.case_routes import router as case_router
from app.api.v1.routers import (
    uc01_registration,
    uc02_amendment,
    uc03_termination,
    uc04_authorization,
)
from app.core.config import get_settings
from app.core.logging import get_logger, generate_request_id
from app.core.middleware import RateLimitMiddleware
from app.core.db.database import Base, engine

settings = get_settings()

logger = get_logger("business-licensing-service")
logger.service = "business-licensing-service"


def _register_schema_models() -> None:
    """
    EN: Import ORM models so tables are registered on Base.metadata.
    VI: Import ORM models de dang ky bang vao Base.metadata.
    """
    module_names = [
        "capital_change_db",
        "change_business_lines_db",
        "dissolution_db",
        "headquarters_change_db",
        "legal_representative_change_db",
        "member_shareholder_change_db",
        "resumption_db",
        "review_task_db",
        "temporary_suspension_db",
    ]
    for module_name in module_names:
        importlib.import_module(f"app.models.{module_name}")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Business Licensing Service",
)


@app.on_event("startup")
def init_schema() -> None:
    """
    EN: Ensure required tables exist before serving traffic.
    VI: Dam bao cac bang can thiet ton tai truoc khi phuc vu.
    """
    try:
        _register_schema_models()
        Base.metadata.create_all(engine)
        logger.info(
            "schema_init_ok",
            extra={"service": "business-licensing-service"},
        )
    except Exception:
        logger.error(
            "schema_init_failed",
            extra={"service": "business-licensing-service"},
            exc_info=True,
        )
        raise


# Downstream services should not expose CORS. The gateway handles CORS.
app.add_middleware(RateLimitMiddleware)


@app.middleware("http")
async def log_request_middleware(request, call_next):
    """
    EN: Log each request with duration and response status.
    VI: Ghi nhat ky moi request voi thoi luong va trang thai phan hoi.
    """
    request_id = request.headers.get("X-Request-ID", generate_request_id())
    start_time = time.time()

    client_ip = request.headers.get(
        "X-Forwarded-For",
        request.client.host if request.client else "unknown",
    ).split(",")[0].strip()

    try:
        response = await call_next(request)
        duration_ms = (time.time() - start_time) * 1000

        logger.info(
            "request_completed",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration_ms": round(duration_ms, 2),
                "client_ip": client_ip,
                "service": "business-licensing-service",
            },
        )

        response.headers["X-Request-ID"] = request_id
        return response

    except Exception:
        duration_ms = (time.time() - start_time) * 1000
        logger.error(
            "request_failed",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "duration_ms": round(duration_ms, 2),
                "client_ip": client_ip,
                "service": "business-licensing-service",
            },
            exc_info=True,
        )
        raise


@app.get("/", include_in_schema=False)
def root() -> dict:
    """
    EN: Return basic service info for smoke checks.
    VI: Tra thong tin dich vu co ban cho kiem tra nhanh.
    """
    return {
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "ok",
    }


@app.get("/health", include_in_schema=False)
def health() -> dict:
    """
    EN: Liveness probe - returns 200 if process is running.
    VI: Probe song - tra ve 200 neu tien trinh dang chay.
    """
    return {"status": "healthy", "service": "business-licensing-service"}


@app.get("/ready", include_in_schema=False)
async def readiness() -> dict:
    """
    EN: Readiness probe - verifies external service URLs are configured.
    VI: Probe san sang - xac minh URL dich vu ben ngoai da duoc cau hinh.
    """
    try:
        policy_url = getattr(settings, "POLICY_SERVICE_URL", None)
        if not policy_url or policy_url == "http://<host>:<port>":
            logger.error(
                "Readiness check failed: POLICY_SERVICE_URL not configured"
            )
            raise HTTPException(
                status_code=503,
                detail="Service not ready: POLICY_SERVICE_URL not configured",
            )

        audit_url = getattr(settings, "AUDIT_SERVICE_URL", None)
        if not audit_url or audit_url == "http://<host>:<port>":
            logger.error(
                "Readiness check failed: AUDIT_SERVICE_URL not configured"
            )
            raise HTTPException(
                status_code=503,
                detail="Service not ready: AUDIT_SERVICE_URL not configured",
            )

        return {
            "status": "ready",
            "service": "business-licensing-service",
            "dependencies": {
                "policy-service": policy_url,
                "audit-service": audit_url,
            },
        }
    except HTTPException:
        raise
    except Exception:
        logger.error("Readiness check failed", exc_info=True)
        raise HTTPException(
            status_code=503,
            detail="Service not ready: dependency check failed",
        )


@app.get("/metrics", include_in_schema=False)
def metrics() -> Response:
    """
    EN: Expose default Prometheus metrics for scraping.
    VI: Xuat so lieu Prometheus mac dinh de thu thap.
    """
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.on_event("startup")
async def startup_event():
    """
    EN: Log service startup.
    VI: Ghi nhat ky khoi dong dich vu.
    """
    try:
        logger.info(
            "service_started",
            extra={
                "service": "business-licensing-service",
                "version": settings.APP_VERSION,
                "env": settings.ENV,
            },
        )
    except Exception as exc:
        logger.error(
            "Startup failed - service will not start",
            exc_info=True,
            extra={
                "service": "business-licensing-service",
                "env": settings.ENV,
                "error_type": type(exc).__name__,
            },
        )
        raise exc


@app.on_event("shutdown")
async def shutdown_event():
    """
    EN: Log service shutdown.
    VI: Ghi nhat ky tat dich vu.
    """
    logger.info(
        "service_stopped",
        extra={"service": "business-licensing-service"},
    )


app.include_router(
    procedure_routes.router,
    prefix="/api/v1",
    tags=["procedures"],
)
app.include_router(review_routes.router, prefix="/api/v1", tags=["reviews"])

app.include_router(uc01_registration.router)
app.include_router(uc02_amendment.router)
app.include_router(uc03_termination.router)
app.include_router(uc04_authorization.router)

app.include_router(ai_teaching.router, prefix="/api/v1")
app.include_router(case_router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", port=settings.PORT, reload=True)
