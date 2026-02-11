# ============================================
# File: hccvn-runtime/services/policy-service/app/api/health.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi
# Imports (VI): fastapi
# Functions (EN): health
# Functions (VI): health
# Classes (EN): none
# Classes (VI): none
# Variables (EN): router
# Variables (VI): router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/policy-service/app/api/health.py
from fastapi import APIRouter
router = APIRouter()
@router.get("/health")
def health(): return {"status": "ok"}