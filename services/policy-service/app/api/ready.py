# ============================================
# File: hccvn-runtime/services/policy-service/app/api/ready.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi
# Imports (VI): fastapi
# Functions (EN): ready
# Functions (VI): ready
# Classes (EN): none
# Classes (VI): none
# Variables (EN): router
# Variables (VI): router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/policy-service/app/api/ready.py
from fastapi import APIRouter
router = APIRouter()
@router.get("/ready")
def ready(): return {"ready": True}