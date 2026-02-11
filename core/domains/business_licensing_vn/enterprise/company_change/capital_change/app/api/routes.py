# ============================================
# File: hccvn-runtime/core/domains/business_licensing_vn/enterprise/company_change/capital_change/app/api/routes.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, app.api.capital_change_routes
# Imports (VI): fastapi, app.api.capital_change_routes
# Functions (EN): none
# Functions (VI): none
# Classes (EN): none
# Classes (VI): none
# Variables (EN): router
# Variables (VI): router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# app/api/routes.py
from fastapi import APIRouter
from app.api.capital_change_routes import router as capital_router

router = APIRouter()
router.include_router(capital_router, tags=["CapitalChange"])