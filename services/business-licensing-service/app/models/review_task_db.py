# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/models/review_task_db.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): sqlalchemy, sqlalchemy.dialects.postgresql, app.core.db.database
# Imports (VI): sqlalchemy, sqlalchemy.dialects.postgresql, app.core.db.database
# Functions (EN): none
# Functions (VI): none
# Classes (EN): ReviewTask
# Classes (VI): ReviewTask
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File: services/business-licensing-service/app/models/review_task_db.py
# PHASE 6 – HITL REVIEW MODEL (STRUCTURE ONLY)
# DATABASE STRUCTURE ONLY – NO BUSINESS LOGIC – NO SIDE EFFECTS

"""
Review Task ORM model (structure only)
Mô hình ORM cho nhiệm vụ rà soát (chỉ cấu trúc)

Defines database table structure for human-in-the-loop review tasks.
Định nghĩa cấu trúc bảng cho nhiệm vụ rà soát có con người tham gia.

No business logic, validation, or side effects included.
Không chứa logic nghiệp vụ, xác thực, hay tác dụng phụ.
"""

from sqlalchemy import Column, DateTime, String, Text
from sqlalchemy.dialects.postgresql import UUID

from app.core.db.database import Base


class ReviewTask(Base):
    __tablename__ = "review_task"

    id = Column(UUID(as_uuid=True), primary_key=True)
    procedure_id = Column(UUID(as_uuid=True), index=True, nullable=False)
    procedure_code = Column(String, index=True, nullable=False)
    status = Column(String, index=True, nullable=False)
    sla_due_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, nullable=False)
    updated_at = Column(DateTime, nullable=False)

    # Final human decision metadata
    decision_action = Column(String, nullable=True)
    decision_reason = Column(Text, nullable=True)
    decided_by_role = Column(String, nullable=True)
    decided_by_actor = Column(String, nullable=True)
    decision_made_at = Column(DateTime, nullable=True)
