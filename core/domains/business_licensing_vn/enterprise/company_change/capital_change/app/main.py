# ============================================
# File: hccvn-runtime/core/domains/business_licensing_vn/enterprise/company_change/capital_change/app/main.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, app.api.routes
# Imports (VI): fastapi, app.api.routes
# Functions (EN): none
# Functions (VI): none
# Classes (EN): none
# Classes (VI): none
# Variables (EN): app
# Variables (VI): app
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# services/enterprise-capital-change/app/main.py
from fastapi import FastAPI
from app.api.routes import router

app = FastAPI(
    title="Enterprise Capital Change Service",
    version="1.0",
    description="Legal-first backend. No approval, no legal interpretation."
)

app.include_router(router, prefix="/api/enterprise/capital-change")