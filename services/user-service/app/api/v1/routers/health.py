# ============================================
# File: hccvn-runtime/services/user-service/app/api/v1/routers/health.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi
# Imports (VI): fastapi
# Functions (EN): health, ready
# Functions (VI): health, ready
# Classes (EN): none
# Classes (VI): none
# Variables (EN): router
# Variables (VI): router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# =========================================================
# File Path: services/user-service/app/api/v1/routers/health.py
# =========================================================
"""
Health Router

EN: Health & readiness probes.
VI: Probe sức khoẻ & sẵn sàng.
"""

from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
def health():
    return {"status": "healthy"}


@router.get("/ready")
def ready():
    return {"status": "ready"}