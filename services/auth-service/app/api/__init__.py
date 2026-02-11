# ============================================
# File: hccvn-runtime/services/auth-service/app/api/__init__.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): auth, admin, cases
# Imports (VI): auth, admin, cases
# Functions (EN): none
# Functions (VI): none
# Classes (EN): none
# Classes (VI): none
# Variables (EN): __all__
# Variables (VI): __all__
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
API routes module.

EN: FastAPI routers for authentication endpoints
VI: Router FastAPI cho các endpoint xác thực
"""

from app.api.auth import router as auth_router
from app.api.admin import router as admin_router
from app.api.cases import router as cases_router

__all__ = ["auth_router", "admin_router", "cases_router"]