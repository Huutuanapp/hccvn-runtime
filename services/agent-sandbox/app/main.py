# ============================================
# File: hccvn-runtime/services/agent-sandbox/app/main.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, fastapi.middleware.cors, os, sys, core.logging, core.config, api.routes
# Imports (VI): fastapi, fastapi.middleware.cors, os, sys, core.logging, core.config, api.routes
# Functions (EN): health_check, readiness_check
# Functions (VI): health_check, readiness_check
# Classes (EN): none
# Classes (VI): none
# Variables (EN): settings, logger, app
# Variables (VI): settings, logger, app
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/agent-sandbox/app/main.py

Purpose (EN):
Agent Sandbox - Read-only environment for agent simulation and testing
- No direct database writes
- No request blocking
- Fully disabled when AGENT_SANDBOX_ENABLED=false
- Accessible at /agents/* when enabled

Purpose (VI):
Agent Sandbox - Môi trường chỉ đọc để mô phỏng và thử nghiệm agent
- Không ghi trực tiếp vào cơ sở dữ liệu
- Không chặn yêu cầu
- Hoàn toàn vô hiệu hóa khi AGENT_SANDBOX_ENABLED=false
- Có thể truy cập tại /agents/* khi được bật
"""

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.logging import get_logger
from app.core.config import get_settings
from app.api.routes import router as sandbox_router

settings = get_settings()
logger = get_logger("agent-sandbox")
logger.service = "agent-sandbox"

app = FastAPI(
    title="Agent Sandbox",
    version="0.1.0",
    description="Read-only sandbox for agent simulation and testing",
    openapi_url=None if settings.ENV == "production" else "/openapi.json",
    docs_url=None if settings.ENV == "production" else "/docs",
    redoc_url=None if settings.ENV == "production" else "/redoc",
)

# EN: CORS configuration for agent sandbox
# VI: Cấu hình CORS cho agent sandbox
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],  # Read-only: no PUT/DELETE
    allow_headers=["Content-Type", "Authorization"],
    expose_headers=["Content-Length", "X-Request-Id"],
)

# EN: Include sandbox routes
# VI: Bao gồm các route của sandbox
app.include_router(sandbox_router, prefix="/agents", tags=["Agent Sandbox"])


@app.get("/health")
async def health_check():
    """
    EN: Health check endpoint
    VI: Endpoint kiểm tra sức khỏe
    """
    return {
        "status": "healthy",
        "service": "agent-sandbox",
        "sandbox_enabled": settings.AGENT_SANDBOX_ENABLED,
    }


@app.get("/ready")
async def readiness_check():
    """
    EN: Readiness check endpoint
    VI: Endpoint kiểm tra sẵn sàng
    """
    return {
        "status": "ready",
        "service": "agent-sandbox",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=settings.PORT,
        log_config=None,  # Use custom logging
    )