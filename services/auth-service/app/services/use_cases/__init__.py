# ============================================
# File: hccvn-runtime/services/auth-service/app/services/use_cases/__init__.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): register_user_use_case
# Imports (VI): register_user_use_case
# Functions (EN): none
# Functions (VI): none
# Classes (EN): none
# Classes (VI): none
# Variables (EN): __all__
# Variables (VI): __all__
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md

APPLICATION LAYER – Use cases for auth workflows
DDD: Coordinates domain services, handles DB via repositories, no business logic
"""
from app.services.use_cases.register_user_use_case import RegisterUserUseCase

__all__ = ["RegisterUserUseCase"]
