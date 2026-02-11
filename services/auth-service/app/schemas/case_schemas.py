# ============================================
# File: hccvn-runtime/services/auth-service/app/schemas/case_schemas.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pydantic, typing, datetime
# Imports (VI): pydantic, typing, datetime
# Functions (EN): none
# Functions (VI): none
# Classes (EN): CaseCreateRequest, CaseResponse, CaseListResponse, DocumentCreateRequest, DocumentResponse, ExplainabilityResponse
# Classes (VI): CaseCreateRequest, CaseResponse, CaseListResponse, DocumentCreateRequest, DocumentResponse, ExplainabilityResponse
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
File: services/auth-service/app/schemas/case_schemas.py
EN: DTOs for cases, documents, explainability traces.
VI: DTO cho hồ sơ, tài liệu, và giải trình.
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Any
from datetime import datetime


class CaseCreateRequest(BaseModel):
    title: str = Field(..., description="Case title / tiêu đề hồ sơ")
    type: str = Field("business_licensing", description="Case type / loại hồ sơ")
    metadata: Optional[dict] = Field(None, description="Extra metadata / siêu dữ liệu bổ sung")


class CaseResponse(BaseModel):
    id: int
    external_id: Optional[str] = None
    title: str
    status: str
    type: str
    submitter_id: Optional[int] = None
    assigned_to: Optional[int] = None
    metadata: Optional[dict] = None
    created_at: datetime
    updated_at: datetime


class CaseListResponse(BaseModel):
    success: bool
    total: int
    items: List[CaseResponse]


class DocumentCreateRequest(BaseModel):
    name: str = Field(..., description="Document name / tên tài liệu")
    type: str = Field(..., description="Document type / loại tài liệu")
    size: Optional[int] = Field(None, description="Size in bytes / kích thước bytes")
    storage_uri: Optional[str] = Field(None, description="Storage URI / đường dẫn lưu trữ")
    ai_summary: Optional[str] = None
    ai_metadata: Optional[dict] = None


class DocumentResponse(BaseModel):
    id: int
    case_id: int
    name: str
    type: str
    size: Optional[int] = None
    storage_uri: Optional[str] = None
    status: str
    ai_summary: Optional[str] = None
    ai_metadata: Optional[dict] = None
    created_at: datetime
    updated_at: datetime


class ExplainabilityResponse(BaseModel):
    trace_id: str
    audit_events: List[Any]
    source: str = Field(..., description="mongo|stub")