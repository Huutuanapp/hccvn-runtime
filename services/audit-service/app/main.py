# ============================================
# File: hccvn-runtime/services/audit-service/app/main.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, contextlib, logging, app.api.audit_routes, app.core.database
# Imports (VI): fastapi, contextlib, logging, app.api.audit_routes, app.core.database
# Functions (EN): lifespan, health_check, readiness_check
# Functions (VI): lifespan, health_check, readiness_check
# Classes (EN): none
# Classes (VI): none
# Variables (EN): _db_initialized, logger, app
# Variables (VI): _db_initialized, logger, app
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/audit-service/app/main.py

EN:
Audit service entry point with DB initialization.

VI:
Điểm khởi động audit-service, khởi tạo DB.
"""

from fastapi import FastAPI
from contextlib import asynccontextmanager
import logging
from app.api.audit_routes import router as audit_router
from app.core.database import Base, engine

# Global flag for initialization
_db_initialized = False
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize database
    global _db_initialized
    try:
        Base.metadata.create_all(bind=engine)
        _db_initialized = True
    except Exception as e:
        logger.warning("Database initialization failed on startup: %s", e)
        _db_initialized = False
    yield
    # Shutdown: Cleanup if needed

app = FastAPI(
    title="Audit Service",
    description="Immutable audit & explainability service",
    version="2.0.0",
    lifespan=lifespan
)

app.include_router(audit_router, prefix="/audit", tags=["Audit"])


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/ready")
def readiness_check():
    """Readiness probe - checks if DB is ready"""
    if _db_initialized:
        return {"status": "ready"}
    else:
        # Try to initialize DB on demand
        try:
            Base.metadata.create_all(bind=engine)
            return {"status": "ready"}
        except Exception as e:
            return {"status": "not_ready", "error": str(e)}, 503