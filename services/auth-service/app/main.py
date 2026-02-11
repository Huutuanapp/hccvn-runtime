# ============================================
# File: hccvn-runtime/services/auth-service/app/main.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, fastapi.responses, fastapi.middleware.cors, logging, contextlib, app.core.config, app.core.database, app.models.user, app.api, app.api.admin, app.api.jwks_routes, app.services, app.core.middleware
# Imports (VI): fastapi, fastapi.responses, fastapi.middleware.cors, logging, contextlib, app.core.config, app.core.database, app.models.user, app.api, app.api.admin, app.api.jwks_routes, app.services, app.core.middleware
# Functions (EN): lifespan, global_exception_handler, health, root
# Functions (VI): lifespan, global_exception_handler, health, root
# Classes (EN): none
# Classes (VI): none
# Variables (EN): settings, logger, app
# Variables (VI): settings, logger, app
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/auth-service/app/main.py

Purpose:
- FastAPI entry point for Auth-Service.
- Responsible ONLY for bootstrapping, routing, and internal security guards.

EN:
- Auth-Service = JWT ISSUER + Internal IAM endpoints.
- NO runtime authorization, NO policy decision, NO audit aggregation.
- Gateway is the SINGLE trust boundary.

VI:
- Auth-Service chỉ phát hành token + endpoint IAM nội bộ.
- KHÔNG xác thực runtime, KHÔNG policy, KHÔNG audit hệ thống.
- Gateway là ranh giới tin cậy DUY NHẤT.
"""

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import logging
from contextlib import asynccontextmanager

from app.core.config import get_settings
from app.core.database import init_db, engine
from app.models.user import Base, User, UserRole
from app.api import auth_router, cases_router
from app.api.admin import router as admin_router
from app.api.jwks_routes import router as jwks_router
from app.services import hash_password

settings = get_settings()

# ------------------------------------------------------
# LOGGING CONFIGURATION
# ------------------------------------------------------
logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("auth-service")


# ------------------------------------------------------
# APPLICATION LIFESPAN (STARTUP / SHUTDOWN)
# ------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Startup / shutdown lifecycle.

    EN:
    - Enforce SECURITY_FROZEN constraints.
    - Initialize database schema (NO migration logic).
    - Optionally bootstrap admin account.

    VI:
    - Áp dụng chế độ SECURITY_FROZEN.
    - Khởi tạo DB (KHÔNG migrate).
    - Tùy chọn tạo tài khoản admin từ env.
    """
    logger.info("🚀 Starting Auth-Service")
    logger.info(f"ENV={settings.ENV}")

    # Initialize database (safe in frozen mode)
    try:
        init_db()
        logger.info("✅ Database initialized")

        # Optional admin bootstrap
        if settings.ADMIN_EMAIL and settings.ADMIN_PASSWORD:
            from sqlalchemy.orm import Session
            db = Session(bind=engine)
            try:
                admin = db.query(User).filter(User.email == settings.ADMIN_EMAIL).first()
                if not admin:
                    admin = User(
                        email=settings.ADMIN_EMAIL,
                        password_hash=hash_password(settings.ADMIN_PASSWORD),
                        role=UserRole.ADMIN,
                        is_active=True,
                    )
                    db.add(admin)
                    db.commit()
                    logger.info("✅ Admin account bootstrapped")
                else:
                    logger.info("ℹ️ Admin account already exists")
            finally:
                db.close()

    except Exception as exc:
        logger.error("❌ Startup failed", exc_info=True)
        raise exc

    yield
    logger.info("🛑 Shutting down Auth-Service")


# ------------------------------------------------------
# FASTAPI APP
# ------------------------------------------------------

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
)


# ------------------------------------------------------
# SECURITY FREEZE MIDDLEWARE (INTERNAL GUARD)
# ------------------------------------------------------
from app.core.middleware import SecurityFreezeGuard
app.add_middleware(SecurityFreezeGuard)


# ------------------------------------------------------
# CORS (FRONTEND ACCESS ONLY)
# ------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
logger.info(f"CORS allowed: {settings.allowed_origins_list}")


# ------------------------------------------------------
# GLOBAL EXCEPTION HANDLER
# ------------------------------------------------------
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error("Unhandled exception", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": "Đã xảy ra lỗi hệ thống. Vui lòng thử lại sau.",
        },
    )


# ------------------------------------------------------
# HEALTH & ROOT
# ------------------------------------------------------
@app.get("/health", tags=["Health"])
async def health():
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "env": settings.ENV,
    }


@app.get("/", tags=["Root"])
async def root():
    return {
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "health": "/health",
        "auth": "/api/auth/*",
    }


# ------------------------------------------------------
# ROUTERS
# ------------------------------------------------------
app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(cases_router)
app.include_router(jwks_router)

logger.info("✅ Auth & Admin routes registered")


# ------------------------------------------------------
# LOCAL RUN (DEV ONLY)
# ------------------------------------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="debug" if settings.DEBUG else "info",
    )