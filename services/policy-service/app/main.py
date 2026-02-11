# ============================================
# File: hccvn-runtime/services/policy-service/app/main.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, app.core.config, app.api.evaluate_routes, app.api.health, app.api.ready, app.api.business_routes, app.api.metrics
# Imports (VI): fastapi, app.core.config, app.api.evaluate_routes, app.api.health, app.api.ready, app.api.business_routes, app.api.metrics
# Functions (EN): none
# Functions (VI): none
# Classes (EN): none
# Classes (VI): none
# Variables (EN): s, app
# Variables (VI): s, app
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/policy-service/app/main.py
"""
Policy Service entrypoint.
"""
from fastapi import FastAPI
from app.core.config import get_settings
from app.api.evaluate_routes import router as eval_router
from app.api.health import router as health_router
from app.api.ready import router as ready_router
from app.api.business_routes import router as business_router
from app.api.metrics import router as metrics_router

s = get_settings()
app = FastAPI(title=s.APP_NAME, version=s.APP_VERSION)

app.include_router(health_router)
app.include_router(ready_router)
app.include_router(metrics_router)
app.include_router(eval_router)
app.include_router(business_router)