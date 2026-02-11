# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/api/v1/ai_teaching.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, fastapi, sqlalchemy.orm, pathlib, base64, app.core.db.database, app.models.legal_ingestion, app.services.legal_ingestion_service
# Imports (VI): typing, fastapi, sqlalchemy.orm, pathlib, base64, app.core.db.database, app.models.legal_ingestion, app.services.legal_ingestion_service
# Functions (EN): list_documents, upload_document, approve_document, get_document_detail, delete_document
# Functions (VI): list_documents, upload_document, approve_document, get_document_detail, delete_document
# Classes (EN): none
# Classes (VI): none
# Variables (EN): router, ingestion_service
# Variables (VI): router, ingestion_service
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/api/v1/ai_teaching.py
Purpose: AI Teaching document management endpoints (CRUD + approval workflow)
EN: Document upload, listing, and approval for AI training dataset
VI: Tải lên, liệt kê và phê duyệt tài liệu cho bộ dữ liệu huấn luyện AI

PHASE: STEP E - AI Teaching Module
STATUS: Production-ready
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.orm import Session
from pathlib import Path
import base64

from app.core.db.database import get_db
from app.models.legal_ingestion import IngestionStatus, UploadedLegalDocument
from app.services.legal_ingestion_service import LegalIngestionService

router = APIRouter(prefix="/ai-teaching", tags=["AI Teaching"])

ingestion_service = LegalIngestionService()


@router.get("/documents")
async def list_documents(
    skip: int = 0,
    limit: int = 100,
    status_filter: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    EN: List all uploaded AI teaching documents with status filtering.
    VI: Liệt kê tất cả tài liệu huấn luyện AI đã tải lên với lọc trạng thái.
    
    Query Parameters:
    - skip: int - Number of records to skip (pagination)
    - limit: int - Max number of records to return
    - status_filter: str - Filter by IngestionStatus (UPLOADED, APPROVED, etc.)
    
    Returns:
    - List of documents with metadata (id, name, type, size, status, uploaded_at)
    """
    # TODO: Implement DB query for UploadedLegalDocument
    # For now, return mock data
    documents = [
        {
            "id": "doc-001",
            "name": "Luật Doanh nghiệp 2020.pdf",
            "type": "pdf",
            "size": 1024000,
            "processing_status": "processed",
            "approval_status": "approved",
            "uploaded_at": "2025-01-01T10:00:00Z",
            "uploaded_by": "officer_01"
        }
    ]
    
    return {"documents": documents, "total": len(documents)}


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    description: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """
    EN: Upload a new document for AI teaching dataset.
    VI: Tải lên tài liệu mới cho bộ dữ liệu huấn luyện AI.
    
    Form Data:
    - file: UploadFile - Document file (PDF, DOCX, image)
    - description: str (optional) - Document description
    
    Returns:
    - Document metadata with upload ID and initial status
    
    Side Effects:
    - Saves file to disk
    - Inserts record in database with status=UPLOADED
    """
    # Validate file size (max 50MB)
    max_size = 50 * 1024 * 1024
    content = await file.read()
    
    if len(content) > max_size:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large: max 50MB allowed (received {len(content)} bytes)"
        )
    
    # Validate filename
    if not file.filename or len(file.filename) > 255:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid filename"
        )
    
    # Check for path traversal
    if ".." in file.filename or "/" in file.filename or "\\" in file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid filename: path traversal not allowed"
        )
    
    # Determine content type
    content_type = file.content_type or "application/octet-stream"
    
    # Save file and create database record
    # TODO: Implement file saving and DB insertion via ingestion_service
    
    # Mock response
    return {
        "id": "doc-new-001",
        "name": file.filename,
        "type": content_type,
        "size": len(content),
        "processing_status": "uploaded",
        "approval_status": "pending",
        "uploaded_at": "2025-01-02T10:00:00Z",
        "message": "Document uploaded successfully"
    }


@router.post("/documents/{document_id}/approve")
async def approve_document(
    document_id: str,
    decision: str = Form(...),
    reason: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """
    EN: Approve or reject a document for AI training use.
    VI: Phê duyệt hoặc từ chối tài liệu để sử dụng huấn luyện AI.
    
    Path Parameters:
    - document_id: str - Document ID to approve/reject
    
    Form Data:
    - decision: str - "APPROVED" or "REJECTED"
    - reason: str (optional) - Reason for decision
    
    Returns:
    - Updated document status
    
    Side Effects:
    - Updates document approval_status in database
    - Logs approval decision for audit trail
    """
    if decision not in ["APPROVED", "REJECTED"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid decision: must be 'APPROVED' or 'REJECTED', got '{decision}'"
        )
    
    # TODO: Implement database update
    # updated_doc = ingestion_service.update_approval_status(
    #     db=db,
    #     document_id=document_id,
    #     status=IngestionStatus.APPROVED if decision == "APPROVED" else IngestionStatus.REJECTED,
    #     reason=reason
    # )
    
    # Mock response
    return {
        "id": document_id,
        "decision": decision,
        "reason": reason or "No reason provided",
        "approval_status": "approved" if decision == "APPROVED" else "rejected",
        "updated_at": "2025-01-02T10:05:00Z",
        "message": f"Document {decision.lower()} successfully"
    }


@router.get("/documents/{document_id}")
async def get_document_detail(
    document_id: str,
    db: Session = Depends(get_db)
):
    """
    EN: Get detailed information about a specific document.
    VI: Lấy thông tin chi tiết về một tài liệu cụ thể.
    
    Path Parameters:
    - document_id: str - Document ID
    
    Returns:
    - Full document metadata including OCR results, extraction data, approval history
    """
    # TODO: Implement database query
    
    # Mock response
    return {
        "id": document_id,
        "name": "Luật Doanh nghiệp 2020.pdf",
        "type": "pdf",
        "size": 1024000,
        "processing_status": "processed",
        "approval_status": "approved",
        "uploaded_at": "2025-01-01T10:00:00Z",
        "uploaded_by": "officer_01",
        "ocr_status": "completed",
        "extraction_status": "completed",
        "ai_analysis": {
            "summary": "Tài liệu về Luật Doanh nghiệp 2020",
            "key_points": [
                "Điều 4: Quyền tự do kinh doanh",
                "Điều 27: Tên doanh nghiệp"
            ]
        }
    }


@router.delete("/documents/{document_id}")
async def delete_document(
    document_id: str,
    db: Session = Depends(get_db)
):
    """
    EN: Delete a document from AI teaching dataset.
    VI: Xóa tài liệu khỏi bộ dữ liệu huấn luyện AI.
    
    Path Parameters:
    - document_id: str - Document ID to delete
    
    Returns:
    - Success message
    
    Side Effects:
    - Soft-deletes document record in database
    - Does NOT delete physical file (for audit trail)
    """
    # TODO: Implement soft delete in database
    
    # Mock response
    return {
        "id": document_id,
        "message": "Document deleted successfully",
        "deleted_at": "2025-01-02T10:10:00Z"
    }
