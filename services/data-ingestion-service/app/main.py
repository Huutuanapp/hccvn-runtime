# ============================================
# File: hccvn-runtime/services/data-ingestion-service/app/main.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): logging, uuid, os, contextlib, datetime, fastapi, fastapi.responses, sqlalchemy, prometheus_client, time, app.core.config, app.core.database, app.api.v1.routers, app.models.ingestion_metadata
# Imports (VI): logging, uuid, os, contextlib, datetime, fastapi, fastapi.responses, sqlalchemy, prometheus_client, time, app.core.config, app.core.database, app.api.v1.routers, app.models.ingestion_metadata
# Functions (EN): lifespan, log_and_metrics_requests, root, health, metrics, _generate_latest, readiness, value_error_handler, general_exception_handler
# Functions (VI): lifespan, log_and_metrics_requests, root, health, metrics, _generate_latest, readiness, value_error_handler, general_exception_handler
# Classes (EN): none
# Classes (VI): none
# Variables (EN): file_handler, root_logger, logger, app
# Variables (VI): file_handler, root_logger, logger, app
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: app/main.py
Purpose: FastAPI application entrypoint for data-ingestion-service
EN: Complete FastAPI setup with logging, middleware, health checks, and OpenAPI docs
VI: Cài đặt FastAPI hoàn chỉnh với ghi nhật ký, middleware, kiểm tra sức khỏe
"""

import logging
import uuid
import os
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse, Response
from sqlalchemy import text
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
import time

from app.core.config import settings
from app.core.database import engine, init_db, SessionLocal
from app.api.v1.routers import ingestion


# Ensure logs directory exists
os.makedirs(os.path.dirname(settings.LOG_FILE), exist_ok=True)

# Configure structured logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

# Add file handler for audit log
file_handler = logging.FileHandler(settings.LOG_FILE)
file_handler.setFormatter(
    logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
)

# Get root logger
root_logger = logging.getLogger()
root_logger.addHandler(file_handler)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    EN: FastAPI lifespan context (startup and shutdown)
    VI: Vòng đời FastAPI (khởi động và tắt)
    """
    # Startup
    logger.info(f"🚀 Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"Environment: {settings.ENV}")
    logger.info(f"Database: {settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}/{settings.POSTGRES_DB}")

    try:
        # Initialize database
        await init_db()
        logger.info("✅ Database initialized")
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {str(e)}")

    # Check ingestion sources
    if settings.FOLDER_WATCH_ENABLED:
        logger.info(f"📁 Folder watch enabled: {settings.FOLDER_WATCH_PATH}")
    if settings.EMAIL_IMAP_ENABLED:
        logger.info(f"📧 Email IMAP enabled: {settings.EMAIL_IMAP_HOST}")
    if settings.REST_API_ENABLED:
        logger.info("📤 REST API uploads enabled")

    logger.info(f"🔧 Max concurrent uploads: {settings.MAX_CONCURRENT_UPLOADS}")
    logger.info(f"📦 Chunk size: {settings.CHUNK_SIZE} bytes")
    logger.info(f"⏰ Dedup timeout: {settings.DEDUP_TIMEOUT_HOURS} hours")

    yield

    # Shutdown
    logger.info("🛑 Shutting down...")
    logger.info("✅ Graceful shutdown complete")


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="EN: High-throughput data ingestion service for AI learning\nVI: Dịch vụ nhập dữ liệu thông lượng cao cho học AI",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)


# Request logging and metrics middleware
@app.middleware("http")
async def log_and_metrics_requests(request: Request, call_next):
    """
    EN: Log all requests with X-Request-ID and track Prometheus metrics
    VI: Ghi nhật ký tất cả yêu cầu và theo dõi số liệu Prometheus
    """
    from app.core.metrics import http_request_duration_seconds, http_requests_total, http_errors_total
    
    # Generate trace ID if not provided
    trace_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    request.state.trace_id = trace_id

    # Log request
    logger.info(
        f"[{trace_id}] {request.method} {request.url.path} "
        f"- client: {request.client.host if request.client else 'unknown'}"
    )

    # Track request metrics
    start_time = time.time()
    endpoint = request.url.path
    method = request.method
    
    try:
        # Process request
        response = await call_next(request)
        status_code = response.status_code
    except Exception as e:
        # Handle exception and record as 500 error
        logger.error(f"[{trace_id}] Unhandled exception: {str(e)}", exc_info=True)
        http_errors_total.labels(status_code=500).inc()
        http_requests_total.labels(
            method=method,
            endpoint=endpoint,
            status_code=500
        ).inc()
        raise
    
    # Record metrics
    duration = time.time() - start_time
    http_request_duration_seconds.labels(
        method=method,
        endpoint=endpoint
    ).observe(duration)
    
    http_requests_total.labels(
        method=method,
        endpoint=endpoint,
        status_code=status_code
    ).inc()
    
    if status_code >= 400:
        http_errors_total.labels(status_code=status_code).inc()

    # Add trace ID to response
    response.headers["X-Request-ID"] = trace_id
    response.headers["X-Process-Time"] = str(duration)

    return response


# Include routers
app.include_router(ingestion.router)


# Root endpoint
@app.get("/", tags=["health"])
async def root():
    """
    EN: API information endpoint
    VI: Thông tin endpoint API
    """
    return {
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENV,
        "docs": "/docs",
        "status": "running",
        "timestamp": datetime.utcnow().isoformat(),
    }


# Health check (liveness probe)
@app.get("/health", tags=["health"], include_in_schema=False)
async def health():
    """
    EN: Liveness probe endpoint (Kubernetes)
    VI: Endpoint kiểm tra sống (Kubernetes)
    
    Returns 200 if service is running (DB not required)
    """
    return {
        "status": "live",
        "service": settings.APP_NAME,
        "timestamp": datetime.utcnow().isoformat(),
    }


# Prometheus metrics endpoint
@app.get("/metrics", tags=["observability"], include_in_schema=False)
async def metrics():
    """
    EN: Prometheus metrics endpoint for monitoring
    VI: Endpoint Prometheus cho giám sát
    
    CRITICAL metrics exposed:
    - ingestion_requests_total: Success, failure, duplicate rates
    - ingestion_processing_seconds: P99 latency (target <5s)
    - db_pool_active_connections: Connection pool saturation (max 500)
    - dedup_cache_hits_total: Duplicate detection effectiveness
    - http_request_duration_seconds: API endpoint latency
    - ingestion_errors_total: Error rate by type
    
    Usage: curl http://localhost:8082/metrics | grep ingestion_
    """
    return _generate_latest()


def _generate_latest():
    """Helper to return Prometheus metrics in text format"""
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST,
    )


# Readiness check (readiness probe)
@app.get("/ready", tags=["health"], include_in_schema=False)
async def readiness():
    """
    EN: Readiness probe endpoint (Kubernetes)
    VI: Endpoint kiểm tra sẵn sàng (Kubernetes)
    
    Returns 200 only if database is accessible
    """
    try:
        # Test database connection
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()

        pending_count = db.query(IngestionMetadata).filter(
            IngestionMetadata.status == "pending"
        ).count()

        return {
            "status": "ready",
            "database": "ok",
            "pending_ingestions": pending_count,
            "timestamp": datetime.utcnow().isoformat(),
        }

    except Exception as e:
        logger.error(f"Readiness check failed: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "not_ready",
                "database": "error",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat(),
            },
        )


# Exception handlers
@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    """EN: Handle validation errors"""
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": str(exc)},
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """EN: Handle unexpected errors"""
    trace_id = getattr(request.state, "trace_id", "unknown")
    logger.error(f"[{trace_id}] Unhandled exception: {str(exc)}", exc_info=True)

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "Internal server error",
            "trace_id": trace_id,
        },
    )


# Import models at end to avoid circular imports
from app.models.ingestion_metadata import IngestionMetadata


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host=settings.HOST,
        port=settings.PORT,
        log_level=settings.LOG_LEVEL.lower(),
    )