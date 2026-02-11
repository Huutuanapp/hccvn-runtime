# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/main.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, fastapi.middleware.cors, contextlib, typing, app.core.config, app.core.db.session, time, app.core.logging, app.api
# Imports (VI): fastapi, fastapi.middleware.cors, contextlib, typing, app.core.config, app.core.db.session, time, app.core.logging, app.api
# Functions (EN): lifespan, log_request_middleware, root, health_check, readiness_check
# Functions (VI): lifespan, log_request_middleware, root, health_check, readiness_check
# Classes (EN): none
# Classes (VI): none
# Variables (EN): logger, app
# Variables (VI): logger, app
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/ai-procedure-service/app/main.py

Purpose (EN):
FastAPI application entry point for AI Procedure Service.
Configures routes, middleware, CORS, and application lifecycle events.

Purpose (VI):
Điểm khởi đầu ứng dụng FastAPI cho Dịch vụ Xử lý Thủ tục AI.
Cấu hình routes, middleware, CORS, và sự kiện vòng đời ứng dụng.

Status: NEW FILE
"""

# Import: fastapi.FastAPI - Main FastAPI application class
from fastapi import FastAPI
# Import: fastapi.middleware.cors.CORSMiddleware - Cross-Origin Resource Sharing middleware
from fastapi.middleware.cors import CORSMiddleware
# Import: contextlib.asynccontextmanager - Async context manager for lifespan events
from contextlib import asynccontextmanager
# Import: typing.AsyncGenerator - Type hint for async generators
from typing import AsyncGenerator

# Import: app.core.config.settings - Application configuration
from app.core.config import settings
from app.core.db.session import init_db

# Import: Structured JSON logging
import time
from app.core.logging import get_logger, generate_request_id

# EN: Initialize structured JSON logger
# VI: Khởi tạo trình ghi nhật ký JSON có cấu trúc
logger = get_logger("ai-procedure-service")
logger.service = "ai-procedure-service"


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    """
    Application lifespan manager.

    Purpose (EN):
    Manages application startup and shutdown events.
    Initializes resources on startup and cleans up on shutdown.

    Purpose (VI):
    Quản lý sự kiện khởi động và tắt ứng dụng.
    Khởi tạo tài nguyên khi khởi động và dọn dẹp khi tắt.

    Side Effects:
    - Logs startup message
    - Ensures directories exist
    - Yields control to application
    - Logs shutdown message
    """
    # Startup
    logger.info(
        "service_started",
        extra={
            "service": "ai-procedure-service",
            "version": settings.SERVICE_VERSION,
            "env": settings.ENVIRONMENT,
        }
    )

    # Ensure directories exist
    settings.ensure_directories()
    # Initialize development database schema (SQLite) for local run
    try:
        init_db()
    except Exception as e:  # noqa: BLE001
        logger.error(
            "db_init_failed",
            extra={"service": "ai-procedure-service"},
            exc_info=True,
        )

    yield

    # Shutdown
    logger.info(
        "service_stopped",
        extra={"service": "ai-procedure-service"}
    )


# Create FastAPI application instance
app = FastAPI(
    title="HCCVN-AI Procedure Service",
    description="AI-guided Vietnamese business license procedure processing",
    version=settings.SERVICE_VERSION,
    docs_url="/docs" if settings.ENABLE_SWAGGER_UI else None,
    redoc_url="/redoc" if settings.ENABLE_REDOC else None,
    lifespan=lifespan
)

# EN: CORS removed - gateway-service handles all CORS policies centrally
# VI: CORS đã loại bỏ - gateway-service xử lý tất cả chính sách CORS tập trung
# REASON: Downstream services should NOT have CORS - only gateway
# Previously configured:
#   allow_origins=settings.allowed_origins_list,
#   allow_credentials=True,
#   allow_methods=settings.allowed_methods_list,
#   allow_headers=settings.allowed_headers_list,


# EN: Request logging middleware - structured JSON logging
# VI: Middleware ghi nhật ký request - ghi nhật ký JSON có cấu trúc
@app.middleware("http")
async def log_request_middleware(request, call_next):
	"""
	EN: Log each request with duration and response status.
	VI: Ghi nhật ký mỗi request với thời lượng và trạng thái phản hồi.
	"""
	# EN: Get or generate request ID
	# VI: Nhận hoặc tạo ID yêu cầu
	request_id = request.headers.get("X-Request-ID", generate_request_id())

	# EN: Measure request duration
	# VI: Đo thời lượng yêu cầu
	start_time = time.time()

	# EN: Get client IP
	# VI: Lấy IP khách
	client_ip = request.headers.get(
		"X-Forwarded-For",
		request.client.host if request.client else "unknown"
	).split(",")[0].strip()

	try:
		response = await call_next(request)
		duration_ms = (time.time() - start_time) * 1000

		# EN: Log successful request
		# VI: Ghi nhật ký yêu cầu thành công
		logger.info(
			"request_completed",
			extra={
				"request_id": request_id,
				"method": request.method,
				"path": request.url.path,
				"status_code": response.status_code,
				"duration_ms": round(duration_ms, 2),
				"client_ip": client_ip,
				"service": "ai-procedure-service",
			}
		)

		# EN: Add request ID to response headers
		# VI: Thêm ID yêu cầu vào tiêu đề phản hồi
		response.headers["X-Request-ID"] = request_id
		return response

	except Exception as exc:
		duration_ms = (time.time() - start_time) * 1000

		# EN: Log unhandled exception
		# VI: Ghi nhật ký ngoại lệ không được xử lý
		logger.error(
			"request_failed",
			extra={
				"request_id": request_id,
				"method": request.method,
				"path": request.url.path,
				"duration_ms": round(duration_ms, 2),
				"client_ip": client_ip,
				"service": "ai-procedure-service",
			},
			exc_info=True,
		)
		raise


@app.get("/")
async def root():
    """
    Root endpoint.

    Purpose (EN):
    Provides basic service information and health status.

    Purpose (VI):
    Cung cấp thông tin dịch vụ cơ bản và trạng thái sức khỏe.

    Returns:
        dict: Service information including name, version, and status
    """
    return {
        "service": settings.SERVICE_NAME,
        "version": settings.SERVICE_VERSION,
        "status": "operational",
        "environment": settings.ENVIRONMENT,
        "docs_url": "/docs" if settings.ENABLE_SWAGGER_UI else None
    }


@app.get("/health")
async def health_check():
    """
    Health check endpoint.

    Purpose (EN):
    Kubernetes/Docker health check endpoint.
    Returns service health status for monitoring.

    Purpose (VI):
    Điểm kiểm tra sức khỏe cho Kubernetes/Docker.
    Trả về trạng thái sức khỏe dịch vụ để giám sát.

    Returns:
        dict: Health status with timestamp
    """
    return {
        "status": "healthy",
        "service": settings.SERVICE_NAME,
        "version": settings.SERVICE_VERSION
    }


@app.get("/ready")
async def readiness_check():
    """
    Readiness check endpoint.

    Purpose (EN):
    Kubernetes readiness probe endpoint.
    Indicates if service is ready to accept traffic.

    Purpose (VI):
    Điểm kiểm tra sẵn sàng cho Kubernetes.
    Cho biết dịch vụ đã sẵn sàng nhận traffic chưa.

    Returns:
        dict: Readiness status
    """
    # TODO: Add actual readiness checks (database connection, etc.)
    return {
        "status": "ready",
        "service": settings.SERVICE_NAME
    }


# Import: app.api routers (EN): attach feature routers for documents, analysis, workflows, legal guidance
# Import: app.api routers (VI): gắn router cho tài liệu, phân tích, quy trình, và hướng dẫn pháp lý
from app.api import (
    procedure_analysis,
    document_upload,
    workflow_training,
    legal_guidance,
)

app.include_router(
    document_upload.router,
    prefix=f"{settings.API_V1_PREFIX}",
    tags=["documents"],
)
app.include_router(
    procedure_analysis.router,
    prefix=f"{settings.API_V1_PREFIX}",
    tags=["ai-analysis"],
)
app.include_router(
    workflow_training.router,
    prefix=f"{settings.API_V1_PREFIX}",
    tags=["workflows"],
)
app.include_router(
    legal_guidance.router,
    prefix=f"{settings.API_V1_PREFIX}",
    tags=["legal-guidance"],
)


if __name__ == "__main__":
    # Import: uvicorn - ASGI server
    import uvicorn

    # Run server
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
