# ============================================
# File: hccvn-runtime/services/agent-sandbox/app/adapters/__init__.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): openapi_reader, audit_reader
# Imports (VI): openapi_reader, audit_reader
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
File Path: services/agent-sandbox/app/adapters/__init__.py

Purpose (EN):
Adapters module for agent-sandbox
Provides read-only access to external systems

Purpose (VI):
Mô-đun adapters cho agent-sandbox
Cung cấp truy cập chỉ đọc vào các hệ thống bên ngoài
"""

from .openapi_reader import OpenAPIReader
from .audit_reader import AuditReader

__all__ = ["OpenAPIReader", "AuditReader"]