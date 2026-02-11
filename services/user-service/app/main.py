# ============================================
# File: hccvn-runtime/services/user-service/app/main.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, contextlib, logging, time, app.core.config, app.core.database, app.api.v1.routers.routes
# Imports (VI): fastapi, contextlib, logging, time, app.core.config, app.core.database, app.api.v1.routers.routes
# Functions (EN): lifespan, request_logger, root, health, ready
# Functions (VI): lifespan, request_logger, root, health, ready
# Classes (EN): none
# Classes (VI): none
# Variables (EN): settings, logger, app
# Variables (VI): settings, logger, app
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File: services/user-service/app/main.py
"""
Purpose:
EN:
- FastAPI entry point for user-service.
- Business service ONLY (no auth, no policy, no JWT).
- Trust boundary is enforced at Gateway.

VI:
- Điểm khởi động user-service.
- CHỈ xử lý nghiệp vụ (không auth, không policy, không JWT).
- Ranh giới tin cậy nằm ở Gateway.
"""

from fastapi import FastAPI, Request
from contextlib import asynccontextmanager
import logging
import time

from app.core.config import get_settings
from app.core.database import init_db
from app.api.v1.routers.routes import router as v1_router

settings = get_settings()

# ======================================================
# LOGGING
# ======================================================
logging.basicConfig(
    level=logging.INFO if not settings.DEBUG else logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("user-service")


# ======================================================
# LIFESPAN (STARTUP / SHUTDOWN)
# ======================================================
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    EN:
    - Initialize infrastructure on startup.
    - Fail fast if database is unavailable.

    VI:
    - Khởi tạo hạ tầng khi start.
    - Fail fast nếu DB lỗi.
    """
    logger.info("🚀 Starting user-service")
    logger.info(f"ENV={settings.ENV}")

    try:
        init_db()
        logger.info("✅ Database initialized")
    except Exception as exc:
        logger.exception("❌ Database init failed")
        raise exc

    yield

    logger.info("🛑 Shutting down user-service")


# ======================================================
# FASTAPI APP
# ======================================================
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    description="""
    ## HCCVN-AI User Service

    **EN**
    - Manages user profiles and AI feedback.
    - Receives identity ONLY from Gateway.
    - No authentication or authorization logic.
    - Append-only audit & deterministic AI support.

    **VI**
    - Quản lý hồ sơ người dùng và phản hồi AI.
    - Chỉ tin identity do Gateway gắn vào.
    - Không xử lý xác thực hay phân quyền.
    - Hỗ trợ audit bất biến và AI xác định.
    """,
)


# ======================================================
# REQUEST LOGGING (PASSIVE)
# ======================================================
@app.middleware("http")
async def request_logger(request: Request, call_next):
    """
    EN:
    - Passive request logging.
    - trace_id / request_id is propagated from Gateway.

    VI:
    - Log thụ động request.
    - trace_id / request_id do Gateway truyền xuống.
    """
    start = time.time()
    trace_id = request.headers.get("X-Trace-Id")

    response = await call_next(request)

    deterministic_duration = request.headers.get("X-Deterministic-Duration-Ms")
    if deterministic_duration is not None:
        try:
            duration_ms = float(deterministic_duration)
        except ValueError:
            duration_ms = (time.time() - start) * 1000
    else:
        duration_ms = (time.time() - start) * 1000
    logger.info(
        f"{request.method} {request.url.path} "
        f"{response.status_code} {duration_ms:.2f}ms "
        f"trace_id={trace_id}"
    )

    return response


# ======================================================
# HEALTH PROBES (INFRA ONLY)
# ======================================================
@app.get("/", tags=["health"], include_in_schema=False)
def root():
    return {
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "env": settings.ENV,
        "status": "ok",
    }


@app.get("/health", tags=["health"], include_in_schema=False)
def health():
    return {"status": "healthy"}


@app.get("/ready", tags=["health"], include_in_schema=False)
def ready():
    """
    EN: Readiness probe (DB connectivity)
    VI: Probe sẵn sàng (kết nối DB)
    """
    try:
        from app.core.database import SessionLocal
        db = SessionLocal()
        db.execute("SELECT 1")
        db.close()
        return {"status": "ready"}
    except Exception as exc:
        logger.exception("Readiness failed")
        return {"status": "not_ready", "error": str(exc)}


# ======================================================
# ROUTERS
# ======================================================
app.include_router(v1_router)


# ======================================================
# LOCAL DEV ENTRYPOINT
# ======================================================
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="debug" if settings.DEBUG else "info",
    )