# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/api/v1/routers/__init__.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): none
# Imports (VI): none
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
File: services/business-licensing-service/app/api/v1/routers/__init__.py
Purpose: V1 routers for UC-01 through UC-04 API endpoints
"""

from app.api.v1.routers import uc01_registration
from app.api.v1.routers import uc02_amendment
from app.api.v1.routers import uc03_termination
from app.api.v1.routers import uc04_authorization

__all__ = [
    "uc01_registration",
    "uc02_amendment",
    "uc03_termination",
    "uc04_authorization",
]