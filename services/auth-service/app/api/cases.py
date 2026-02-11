# ============================================
# File: hccvn-runtime/services/auth-service/app/api/cases.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, sqlalchemy.orm, typing, app.core.database, app.core.mongo, app.api.auth, app.models.case_document, app.schemas.case_schemas, app.models.user
# Imports (VI): fastapi, sqlalchemy.orm, typing, app.core.database, app.core.mongo, app.api.auth, app.models.case_document, app.schemas.case_schemas, app.models.user
# Functions (EN): _to_case_response, _to_doc_response, list_cases, create_case, get_case, add_document, explain_trace
# Functions (VI): _to_case_response, _to_doc_response, list_cases, create_case, get_case, add_document, explain_trace
# Classes (EN): none
# Classes (VI): none
# Variables (EN): router
# Variables (VI): router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
File: services/auth-service/app/api/cases.py
Purpose:
- Case / Document CRUD aligned with new core schema.
- Explainability endpoint backed by Mongo trace cache.

EN:
- Minimal orchestration-only endpoints; business rules remain in higher layers.
- Protected by internal auth (get_current_user).

VI:
- Endpoint tối giản cho hồ sơ/tài liệu; luật nghiệp vụ xử lý ở tầng trên.
- Bảo vệ bằng xác thực nội bộ (get_current_user).
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.core.mongo import get_mongo_db
from app.api.auth import get_current_user
from app.models.case_document import Case, Document
from app.schemas.case_schemas import (
    CaseCreateRequest,
    CaseResponse,
    CaseListResponse,
    DocumentCreateRequest,
    DocumentResponse,
    ExplainabilityResponse,
)
from app.models.user import User

router = APIRouter(prefix="/api/cases", tags=["Cases / Documents"])


def _to_case_response(case: Case) -> CaseResponse:
    """
    EN: Map SQLAlchemy Case -> Pydantic response.
    VI: Chuyển đổi Case SQLAlchemy -> Pydantic response.
    """
    return CaseResponse(
        id=case.id,
        external_id=case.external_id,
        title=case.title,
        status=case.status,
        type=case.type,
        submitter_id=case.submitter_id,
        assigned_to=case.assigned_to,
        metadata=case.metadata,
        created_at=case.created_at,
        updated_at=case.updated_at,
    )


def _to_doc_response(doc: Document) -> DocumentResponse:
    """
    EN: Map SQLAlchemy Document -> Pydantic response.
    VI: Chuyển đổi Document SQLAlchemy -> Pydantic response.
    """
    return DocumentResponse(
        id=doc.id,
        case_id=doc.case_id,
        name=doc.name,
        type=doc.type,
        size=doc.size,
        storage_uri=doc.storage_uri,
        status=doc.status,
        ai_summary=doc.ai_summary,
        ai_metadata=doc.ai_metadata,
        created_at=doc.created_at,
        updated_at=doc.updated_at,
    )


@router.get("/", response_model=CaseListResponse)
async def list_cases(
    skip: int = 0,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    total = db.query(Case).count()
    cases: List[Case] = (
        db.query(Case)
        .order_by(Case.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return CaseListResponse(
        success=True,
        total=total,
        items=[_to_case_response(c) for c in cases],
    )


@router.post("/", response_model=CaseResponse, status_code=status.HTTP_201_CREATED)
async def create_case(
    payload: CaseCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = Case(
        title=payload.title,
        type=payload.type,
        status="draft",
        submitter_id=current_user.id,
        metadata=payload.metadata,
    )
    db.add(case)
    db.commit()
    db.refresh(case)
    return _to_case_response(case)


@router.get("/{case_id}", response_model=CaseResponse)
async def get_case(
    case_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Hồ sơ không tồn tại")
    return _to_case_response(case)


@router.post("/{case_id}/documents", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def add_document(
    case_id: int,
    payload: DocumentCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Hồ sơ không tồn tại")

    doc = Document(
        case_id=case.id,
        name=payload.name,
        type=payload.type,
        size=payload.size,
        storage_uri=payload.storage_uri,
        status="uploaded",
        ai_summary=payload.ai_summary,
        ai_metadata=payload.ai_metadata,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return _to_doc_response(doc)


@router.get("/explain/{trace_id}", response_model=ExplainabilityResponse, tags=["Explainability"])
async def explain_trace(
    trace_id: str,
    current_user: User = Depends(get_current_user),
    mongo_db = Depends(get_mongo_db),
):
    """
    EN: Fetch explainability trace from Mongo cache.
    VI: Lấy dấu vết giải trình từ cache Mongo.
    """
    doc = await mongo_db["explainability_traces"].find_one({"trace_id": trace_id})
    if doc:
        doc.pop("_id", None)
        return ExplainabilityResponse(
            trace_id=trace_id,
            audit_events=doc.get("audit_events", []),
            source="mongo",
        )

    raise HTTPException(status_code=404, detail="Trace không tồn tại")