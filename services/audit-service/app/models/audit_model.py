# ============================================
# File: hccvn-runtime/services/audit-service/app/models/audit_model.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): sqlalchemy, datetime, uuid, app.core.database
# Imports (VI): sqlalchemy, datetime, uuid, app.core.database
# Functions (EN): none
# Functions (VI): none
# Classes (EN): AuditRecord
# Classes (VI): AuditRecord
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/audit-service/app/models/audit_model.py

EN:
SQLAlchemy model for immutable audit records.

VI:
Model SQLAlchemy cho audit log bất biến (immutable).
"""

from sqlalchemy import Column, String, DateTime, JSON
from datetime import datetime
from uuid import uuid4
from app.core.database import Base


class AuditRecord(Base):
    """
    EN:
    Immutable audit record.
    No update / delete allowed at application level.

    VI:
    Bản ghi audit bất biến.
    Không cho phép update / delete ở tầng ứng dụng.
    """

    __tablename__ = "audit_records"

    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    trace_id = Column(String, index=True, nullable=False)
    source_service = Column(String, nullable=False)
    action = Column(String, nullable=False)

    input_data = Column(JSON, nullable=False)
    decision = Column(JSON, nullable=False)
    explanation = Column(String, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)