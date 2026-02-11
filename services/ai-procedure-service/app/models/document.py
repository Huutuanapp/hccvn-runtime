# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/models/document.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): sqlalchemy, sqlalchemy.orm, datetime, uuid, app.core.db.session
# Imports (VI): sqlalchemy, sqlalchemy.orm, datetime, uuid, app.core.db.session
# Functions (EN): none
# Functions (VI): none
# Classes (EN): Document
# Classes (VI): Document
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/ai-procedure-service/app/models/document.py

Purpose (EN):
Database model for uploaded documents (PDF, DOCX, images).
Stores document metadata, file paths, and analysis results.

Purpose (VI):
Model cơ sở dữ liệu cho tài liệu được tải lên (PDF, DOCX, hình ảnh).
Lưu trữ metadata tài liệu, đường dẫn file, và kết quả phân tích.

Status: NEW FILE
"""

# Import: sqlalchemy types
from sqlalchemy import Column, String, Integer, DateTime, Text, JSON, ForeignKey, Boolean
# Import: sqlalchemy.orm.relationship
from sqlalchemy.orm import relationship
# Import: datetime
from datetime import datetime
# Import: uuid
import uuid

# Import: app.core.db.session.Base
from app.core.db.session import Base


class Document(Base):
    """
    Document model.
    
    Purpose (EN):
    Represents uploaded documents for procedure analysis.
    Stores file information, OCR results, and extracted text.
    
    Purpose (VI):
    Đại diện cho tài liệu được tải lên để phân tích thủ tục.
    Lưu trữ thông tin file, kết quả OCR, và văn bản trích xuất.
    
    Attributes:
        id (str): Unique identifier
        procedure_id (str): Foreign key to AI procedure
        filename (str): Original filename
        file_path (str): Storage path on filesystem
        file_size (int): File size in bytes
        file_type (str): MIME type
        file_extension (str): File extension
        upload_status (str): Upload status
        ocr_status (str): OCR processing status
        extracted_text (str): Text extracted from document
        ocr_confidence (float): OCR confidence score
        page_count (int): Number of pages (for PDFs)
        metadata (dict): Additional file metadata
        created_at (datetime): Upload timestamp
    """
    
    __tablename__ = "documents"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # Foreign key to AI procedure
    procedure_id = Column(String(36), ForeignKey("ai_procedures.id"), nullable=True, index=True)
    procedure = relationship("AIProcedure")
    
    # File information
    filename = Column(String(255), nullable=False)
    file_path = Column(String(512), nullable=False)
    file_size = Column(Integer, nullable=True)
    file_type = Column(String(100), nullable=True)
    file_extension = Column(String(10), nullable=True)
    
    # Upload status
    upload_status = Column(String(50), nullable=False, default="uploaded")  # uploaded, processing, completed, failed
    
    # OCR processing
    ocr_status = Column(String(50), nullable=False, default="pending")  # pending, processing, completed, failed, skipped
    extracted_text = Column(Text, nullable=True)
    ocr_confidence = Column(Integer, nullable=True)  # 0-100
    
    # Document properties
    page_count = Column(Integer, nullable=True)
    
    # Additional metadata (JSON)
    procedure_hint = Column(String(100), nullable=True)
    extra_metadata = Column(JSON, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    def __repr__(self) -> str:
        """String representation."""
        return f"<Document(id={self.id}, filename={self.filename}, type={self.file_type})>"
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "procedure_id": self.procedure_id,
            "filename": self.filename,
            "file_size": self.file_size,
            "file_type": self.file_type,
            "file_extension": self.file_extension,
            "upload_status": self.upload_status,
            "ocr_status": self.ocr_status,
            "ocr_confidence": self.ocr_confidence,
            "page_count": self.page_count,
            "procedure_hint": self.procedure_hint,
            "extra_metadata": self.extra_metadata,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
