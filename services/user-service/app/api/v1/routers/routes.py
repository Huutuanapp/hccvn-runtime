# ============================================
# File: hccvn-runtime/services/user-service/app/api/v1/routers/routes.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, users, health
# Imports (VI): fastapi, users, health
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
# File: services/user-service/app/api/v1/routers/routes.py
"""
EN:
- Central router aggregator for user-service v1.
- ONLY this file is included in main.py.

VI:
- Router tổng cho user-service v1.
- CHỈ file này được include vào main.py.
"""

from fastapi import APIRouter

from app.api.v1.routers.users import router as users_router
from app.api.v1.routers.health import router as health_router

router = APIRouter(prefix="/api/v1")

router.include_router(users_router)
router.include_router(health_router)