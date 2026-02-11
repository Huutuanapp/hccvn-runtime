# ============================================
# File: hccvn-runtime/services/auth-service/app/core/__init__.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): config
# Imports (VI): config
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
Core module for authentication service.

EN: Centralized configuration, security, and utilities
VI: Cấu hình tập trung, bảo mật và tiện ích
"""

from app.core.config import Settings, get_settings

__all__ = ["Settings", "get_settings"]