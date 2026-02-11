# ============================================
# File: hccvn-runtime/services/audit-service/app/schemas/audit_schema.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pydantic, typing, datetime
# Imports (VI): pydantic, typing, datetime
# Functions (EN): none
# Functions (VI): none
# Classes (EN): AuditCreate, AuditResponse
# Classes (VI): AuditCreate, AuditResponse
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/audit-service/app/schemas/audit_schema.py

EN:
Pydantic schemas defining audit payload structure.

VI:
Schema định nghĩa cấu trúc dữ liệu audit (quyết định, giải thích).
"""

from pydantic import BaseModel
from typing import Any, Dict, Optional
from datetime import datetime


class AuditCreate(BaseModel):
    """
    EN: Schema used when creating a new audit record.
    VI: Schema dùng khi ghi một bản audit mới.
    """
    trace_id: str
    source_service: str
    action: str
    input_data: Dict[str, Any]
    decision: Dict[str, Any]
    explanation: Optional[str] = None


class AuditResponse(AuditCreate):
    """
    EN: Schema returned to client.
    VI: Schema trả về cho client.
    """
    id: str
    created_at: datetime