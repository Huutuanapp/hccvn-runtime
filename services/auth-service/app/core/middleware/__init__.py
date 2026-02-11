# ============================================
# File: hccvn-runtime/services/auth-service/app/core/middleware/__init__.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): app.core.middleware.security_guard
# Imports (VI): app.core.middleware.security_guard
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
Auth Service Middleware Package
"""

from app.core.middleware.security_guard import SecurityFreezeGuard

__all__ = ["SecurityFreezeGuard"]

