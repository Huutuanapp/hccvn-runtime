# ============================================
# File: hccvn-runtime/services/audit-service/app/services/audit_service.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): sqlalchemy.orm, datetime, app.models.audit_model
# Imports (VI): sqlalchemy.orm, datetime, app.models.audit_model
# Functions (EN): create_audit, list_audits, get_audits_by_trace, get_audits_before_time
# Functions (VI): create_audit, list_audits, get_audits_by_trace, get_audits_before_time
# Classes (EN): none
# Classes (VI): none
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/audit-service/app/services/audit_service.py

EN:
Audit service business logic using PostgreSQL.
Append-only (immutable) write, read-only queries.

VI:
Logic nghiệp vụ audit dùng PostgreSQL.
Ghi bất biến (append-only), chỉ đọc khi truy vấn.
"""

from sqlalchemy.orm import Session
from datetime import datetime
from app.models.audit_model import AuditRecord


# =====================================================
# WRITE OPERATIONS (APPEND-ONLY)
# =====================================================

def create_audit(db: Session, record: AuditRecord) -> AuditRecord:
    """
    EN:
    Persist a new audit record (append-only).
    This function MUST NOT update or delete any record.

    VI:
    Ghi thêm một bản audit mới (bất biến).
    Hàm này KHÔNG được phép update hoặc delete.
    """
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


# =====================================================
# READ OPERATIONS (SAFE / READ-ONLY)
# =====================================================

def list_audits(
    db: Session,
    limit: int = 100,
    offset: int = 0,
) -> list[AuditRecord]:
    """
    EN:
    List audit records with pagination.
    Ordered by newest first.

    VI:
    Lấy danh sách audit có phân trang.
    Sắp xếp theo bản ghi mới nhất trước.
    """
    return (
        db.query(AuditRecord)
        .order_by(AuditRecord.created_at.desc())
        .limit(limit)
        .offset(offset)
        .all()
    )


def get_audits_by_trace(
    db: Session,
    trace_id: str,
) -> list[AuditRecord]:
    """
    EN:
    Get full audit trail for a given trace_id.
    Used by Gateway fan-in explainability.

    VI:
    Lấy toàn bộ audit theo trace_id.
    Dùng cho Gateway fan-in và dashboard explainability.
    """
    return (
        db.query(AuditRecord)
        .filter(AuditRecord.trace_id == trace_id)
        .order_by(AuditRecord.created_at.asc())
        .all()
    )


def get_audits_before_time(
    db: Session,
    before: datetime,
) -> list[AuditRecord]:
    """
    EN:
    Internal helper for retention policy.
    Fetch audits created before a given timestamp.

    VI:
    Hàm hỗ trợ cho retention policy.
    Lấy audit được tạo trước một mốc thời gian.
    """
    return (
        db.query(AuditRecord)
        .filter(AuditRecord.created_at < before)
        .all()
    )