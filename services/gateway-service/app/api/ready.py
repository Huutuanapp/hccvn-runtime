# ============================================
# File: hccvn-runtime/services/gateway-service/app/api/ready.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi
# Imports (VI): fastapi
# Functions (EN): readiness
# Functions (VI): readiness
# Classes (EN): none
# Classes (VI): none
# Variables (EN): router
# Variables (VI): router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
from fastapi import APIRouter

router = APIRouter()

@router.get("/ready")
async def readiness():
    return {"status": "ready"}