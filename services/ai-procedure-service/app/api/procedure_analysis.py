# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/api/procedure_analysis.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, sqlalchemy.orm, app.core.db.session, app.services.document_service, app.services.ai_analysis_service, app.schemas.procedure_input, app.schemas.analysis_result
# Imports (VI): fastapi, sqlalchemy.orm, app.core.db.session, app.services.document_service, app.services.ai_analysis_service, app.schemas.procedure_input, app.schemas.analysis_result
# Functions (EN): get_document_service, get_ai_service, analyze_procedure
# Functions (VI): get_document_service, get_ai_service, analyze_procedure
# Classes (EN): none
# Classes (VI): none
# Variables (EN): router
# Variables (VI): router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/ai-procedure-service/app/api/procedure_analysis.py

Purpose (EN):
FastAPI routes for running AI analysis on stored documents.

Purpose (VI):
Tuyến FastAPI chạy phân tích AI trên tài liệu đã lưu.

Status: NEW FILE
"""

# Import (EN): APIRouter/Depends/HTTPException build FastAPI endpoints
# Import (VI): APIRouter/Depends/HTTPException xây dựng endpoint FastAPI
from fastapi import APIRouter, Depends, HTTPException, status

# Import (EN): Session provides DB access for dependencies
# Import (VI): Session cung cấp truy cập DB cho dependency
from sqlalchemy.orm import Session

# Import (EN): get_db yields SQLAlchemy sessions
# Import (VI): get_db cung cấp phiên SQLAlchemy
from app.core.db.session import get_db

# Import (EN): Services handling document retrieval and AI orchestration
# Import (VI): Dịch vụ xử lý truy xuất tài liệu và điều phối AI
from app.services.document_service import DocumentService
from app.services.ai_analysis_service import AIAnalysisService

# Import (EN): Schemas for request and response payloads
# Import (VI): Schema cho payload yêu cầu và phản hồi
from app.schemas.procedure_input import ProcedureAnalysisRequest
from app.schemas.analysis_result import CombinedAnalysis

router = APIRouter(prefix="/analysis", tags=["ai-analysis"])


def get_document_service() -> DocumentService:
    """Factory: fresh document service per request (no shared state)."""
    return DocumentService()


def get_ai_service() -> AIAnalysisService:
    """Factory: fresh AI analysis orchestrator per request."""
    return AIAnalysisService()


@router.post("/procedures", response_model=CombinedAnalysis, status_code=status.HTTP_200_OK)
def analyze_procedure(request: ProcedureAnalysisRequest, db: Session = Depends(get_db)) -> CombinedAnalysis:
    """
    EN:
    - Purpose: Run mock AI pipeline for a stored document
    - Inputs: ProcedureAnalysisRequest with document_id and optional procedure_hint
    - Outputs: CombinedAnalysis describing extraction, classification, and legal mapping
    - Side Effects: Reads stored file contents (metadata)

    VI:
    - Mục đích: Chạy pipeline AI mô phỏng cho tài liệu đã lưu
    - Đầu vào: ProcedureAnalysisRequest gồm document_id và procedure_hint tùy chọn
    - Đầu ra: CombinedAnalysis mô tả trích xuất, phân loại và ánh xạ pháp lý
    - Tác dụng phụ: Đọc nội dung tệp đã lưu (siêu dữ liệu)
    """
    doc_service = get_document_service()
    ai_service = get_ai_service()

    # Single orchestration flow: fetch document → AI analysis
    doc = doc_service.get_document(db, request.document_id)
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found / Không tìm thấy tài liệu",
        )

    return ai_service.analyze_document(doc.file_path, procedure_hint=request.procedure_hint or doc.procedure_hint)
