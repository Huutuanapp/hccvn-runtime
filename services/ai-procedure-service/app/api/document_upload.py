# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/api/document_upload.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pathlib, base64, fastapi, sqlalchemy.orm, app.core.db.session, app.services.document_service, app.schemas.procedure_input, app.schemas.analysis_result, app.services.ai.document_analyzer
# Imports (VI): pathlib, base64, fastapi, sqlalchemy.orm, app.core.db.session, app.services.document_service, app.schemas.procedure_input, app.schemas.analysis_result, app.services.ai.document_analyzer
# Functions (EN): upload_document
# Functions (VI): upload_document
# Classes (EN): none
# Classes (VI): none
# Variables (EN): router, document_service, analyzer
# Variables (VI): router, document_service, analyzer
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/ai-procedure-service/app/api/document_upload.py

Purpose (EN):
FastAPI routes for uploading documents to be analyzed by AI.

Purpose (VI):
Các tuyến FastAPI để tải tài liệu lên phục vụ phân tích AI.

Status: NEW FILE
"""

# Import (EN): pathlib.Path safely represents filesystem paths
# Import (VI): pathlib.Path biểu diễn đường dẫn hệ thống tệp an toàn
from pathlib import Path

# Import (EN): base64 decodes incoming content safely
# Import (VI): base64 giải mã nội dung gửi đến an toàn
import base64

# Import (EN): APIRouter/Depends/HTTPException for FastAPI routing
# Import (VI): APIRouter/Depends/HTTPException cho định tuyến FastAPI
from fastapi import APIRouter, Depends, HTTPException, status

# Import (EN): Session provides DB access
# Import (VI): Session cung cấp truy cập DB
from sqlalchemy.orm import Session

# Import (EN): get_db dependency yields SQLAlchemy sessions
# Import (VI): get_db dependency cung cấp phiên SQLAlchemy
from app.core.db.session import get_db

# Import (EN): Service responsible for file storage and metadata persistence
# Import (VI): Dịch vụ chịu trách nhiệm lưu trữ tệp và lưu siêu dữ liệu
from app.services.document_service import DocumentService

# Import (EN): Request/response schemas
# Import (VI): Schema yêu cầu/phản hồi
from app.schemas.procedure_input import DocumentUploadRequest
from app.schemas.analysis_result import DocumentAnalysisResult
from app.services.ai.document_analyzer import DocumentAnalyzer

router = APIRouter(prefix="/documents", tags=["documents"])

document_service = DocumentService()
analyzer = DocumentAnalyzer()


@router.post("/upload", response_model=DocumentAnalysisResult, status_code=status.HTTP_201_CREATED)
def upload_document(request: DocumentUploadRequest, db: Session = Depends(get_db)) -> DocumentAnalysisResult:
    """
    EN:
    - Purpose: Accept base64/raw content, persist it, and return a quick analysis summary
    - Inputs: DocumentUploadRequest with filename, content, optional procedure_hint
    - Outputs: DocumentAnalysisResult (mock) for immediate feedback
    - Side Effects: Writes file to disk and inserts DB row
    - Security: Validates file size (max 50MB), filename, and base64 encoding

    VI:
    - Mục đích: Nhận nội dung base64/raw, lưu và trả về tóm tắt phân tích nhanh
    - Đầu vào: DocumentUploadRequest gồm filename, content, procedure_hint tùy chọn
    - Đầu ra: DocumentAnalysisResult (mô phỏng) cho phản hồi tức thì
    - Tác dụng phụ: Ghi tệp xuống đĩa và chèn bản ghi DB
    - Bảo mật: Xác thực kích thước tệp (tối đa 50MB), tên tệp và mã hóa base64
    """
    # EN: Security validation - check filename
    # VI: Xác thực bảo mật - kiểm tra tên tệp
    if not request.filename or len(request.filename) > 255:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename must be non-empty and ≤255 characters",
        )
    
    # EN: Security validation - reject path traversal attempts
    # VI: Xác thực bảo mật - từ chối cố gắng path traversal
    if ".." in request.filename or "/" in request.filename or "\\" in request.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid filename: path traversal not allowed",
        )
    
    # EN: Security validation - check content size (max 50MB)
    # VI: Xác thực bảo mật - kiểm tra kích thước nội dung (tối đa 50MB)
    max_size_bytes = 50 * 1024 * 1024  # 50MB
    if len(request.content) > max_size_bytes * 4 / 3:  # base64 overhead ~4/3
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File too large: max 50MB allowed",
        )
    
    try:
        content_bytes = base64.b64decode(request.content)
    except Exception as decode_err:  # noqa: BLE001
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid base64 content: {decode_err}",
        )
    
    # EN: Verify decoded size doesn't exceed limit
    # VI: Xác minh kích thước giải mã không vượt quá giới hạn
    if len(content_bytes) > max_size_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Decoded file too large: max 50MB allowed",
        )

    document = document_service.store_document(
        db=db,
        filename=request.filename,
        content=content_bytes,
        procedure_hint=request.procedure_hint,
    )

    analysis = analyzer.analyze(Path(document.file_path), procedure_hint=request.procedure_hint)
    return DocumentAnalysisResult(
        document_id=str(document.id),
        document_name=analysis.document_name,
        procedure_hint=analysis.procedure_hint,
        extracted_fields=analysis.extracted_fields,
        sections=analysis.sections,
        engine=analysis.engine,
    )
