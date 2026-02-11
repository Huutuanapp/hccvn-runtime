# ============================================
# File: hccvn-runtime/services/audit-service/app/api/audit_routes.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, sqlalchemy.orm, app.schemas.audit_schema, app.models.audit_model, app.services.audit_service, app.core.database
# Imports (VI): fastapi, sqlalchemy.orm, app.schemas.audit_schema, app.models.audit_model, app.services.audit_service, app.core.database
# Functions (EN): get_db, create_audit_endpoint, list_audit_endpoint, get_audit_by_trace_endpoint
# Functions (VI): get_db, create_audit_endpoint, list_audit_endpoint, get_audit_by_trace_endpoint
# Classes (EN): none
# Classes (VI): none
# Variables (EN): router
# Variables (VI): router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/audit-service/app/api/audit_routes.py

EN:
Audit API with PostgreSQL-backed storage.
Provides append-only write and read-only query endpoints.

VI:
API audit dùng PostgreSQL làm backend.
Ghi bất biến (append-only) và truy vấn chỉ đọc.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.schemas.audit_schema import AuditCreate, AuditResponse
from app.models.audit_model import AuditRecord
from app.services.audit_service import (
    create_audit,
    list_audits,
    get_audits_by_trace,
)
from app.core.database import SessionLocal

router = APIRouter()


# =====================================================
# Database dependency
# =====================================================

def get_db():
    """
    EN: Provide database session.
    VI: Cung cấp session database.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# =====================================================
# WRITE – APPEND ONLY
# =====================================================

@router.post("/", response_model=AuditResponse)
def create_audit_endpoint(
    payload: AuditCreate,
    db: Session = Depends(get_db),
):
    """
    EN:
    Create a new immutable audit record.
    Append-only. No update / delete allowed.

    VI:
    Ghi một bản audit mới (bất biến).
    Chỉ ghi thêm, không chỉnh sửa / xoá.
    """
    record = AuditRecord(**payload.dict())
    saved = create_audit(db, record)

    return AuditResponse(
        id=saved.id,
        created_at=saved.created_at,
        **payload.dict(),
    )


# =====================================================
# READ – LIST (ADMIN / COMPLIANCE)
# =====================================================

@router.get("/", response_model=list[AuditResponse])
def list_audit_endpoint(
    db: Session = Depends(get_db),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
):
    """
    EN:
    List audit records with pagination.
    Ordered by newest first.

    VI:
    Lấy danh sách audit có phân trang.
    Sắp xếp theo bản ghi mới nhất.
    """
    audits = list_audits(db, limit=limit, offset=offset)

    return [
        AuditResponse(
            id=a.id,
            created_at=a.created_at,
            trace_id=a.trace_id,
            source_service=a.source_service,
            action=a.action,
            input_data=a.input_data,
            decision=a.decision,
            explanation=a.explanation,
        )
        for a in audits
    ]


# =====================================================
# READ – TRACE (GATEWAY FAN-IN / DASHBOARD)
# =====================================================

@router.get("/trace/{trace_id}", response_model=list[AuditResponse])
def get_audit_by_trace_endpoint(
    trace_id: str,
    db: Session = Depends(get_db),
):
    """
    EN:
    Get full audit trail for a given trace_id.
    Used by Gateway fan-in explainability.

    VI:
    Lấy toàn bộ audit trail theo trace_id.
    Dùng cho Gateway fan-in và dashboard explainability.
    """
    audits = get_audits_by_trace(db, trace_id)

    return [
        AuditResponse(
            id=a.id,
            created_at=a.created_at,
            trace_id=a.trace_id,
            source_service=a.source_service,
            action=a.action,
            input_data=a.input_data,
            decision=a.decision,
            explanation=a.explanation,
        )
        for a in audits
    ]