# ============================================
# File: hccvn-runtime/services/data-ingestion-service/app/models/ingestion_metadata.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): uuid, datetime, sqlalchemy, sqlalchemy.dialects.postgresql, app.core.database
# Imports (VI): uuid, datetime, sqlalchemy, sqlalchemy.dialects.postgresql, app.core.database
# Functions (EN): none
# Functions (VI): none
# Classes (EN): IngestionMetadata
# Classes (VI): IngestionMetadata
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: app/models/ingestion_metadata.py
Purpose: SQLAlchemy ORM model for ingestion metadata with idempotency
EN: Stores ingestion records with source tracking, deduplication, and AI-prep fields
VI: Lưu trữ các bản ghi nhập dữ liệu với theo dõi nguồn, khử trùng lặp và trường chuẩn bị AI
"""

import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, UUID, DateTime, Integer, Float, Text, LargeBinary,
    Index, UniqueConstraint, CheckConstraint
)
from sqlalchemy.dialects.postgresql import JSON

from app.core.database import Base


class IngestionMetadata(Base):
    """
    EN: Ingestion metadata model storing source documents with idempotency
    
    Purpose:
    - Track all ingested documents with source, timestamp, content hash
    - Prevent duplicate ingestion via (source_type, checksum) unique constraint
    - Store AI-prep fields (extracted_text, detected_language, confidence_score)
    - Enable read-optimized queries for AI pipeline
    
    VI: Mô hình siêu dữ liệu nhập dữ liệu lưu trữ tài liệu nguồn với tính idempotent
    """

    __tablename__ = "ingestion_metadata"

    # Primary key
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        doc="EN: Unique ingestion record ID; VI: ID bản ghi nhập duy nhất",
    )

    # Ingestion source tracking
    source_type = Column(
        String(32),
        nullable=False,
        doc="EN: Source type (folder|email|rest_api); VI: Loại nguồn (thư mục|email|rest_api)",
    )

    source_path = Column(
        String(1024),
        nullable=False,
        doc="EN: Source file path or email identifier; VI: Đường dẫn file hoặc định danh email",
    )

    user_id = Column(
        UUID(as_uuid=True),
        nullable=False,
        doc="EN: User who initiated ingestion (JWT sub claim); VI: Người dùng bắt đầu nhập",
    )

    # Idempotency: unique constraint on (source_type, checksum)
    # Prevents duplicate ingestion within dedup_timeout_hours
    checksum = Column(
        String(128),
        nullable=False,
        doc="EN: SHA256 hash of file content for deduplication; VI: SHA256 hash nội dung tệp",
    )

    # Content metadata
    original_filename = Column(
        String(1024),
        nullable=False,
        doc="EN: Original filename from source; VI: Tên tệp gốc từ nguồn",
    )

    content_type = Column(
        String(128),
        nullable=False,
        default="application/octet-stream",
        doc="EN: MIME type (application/pdf, text/plain, etc.); VI: MIME type",
    )

    file_size_bytes = Column(
        Integer,
        nullable=False,
        doc="EN: File size in bytes; VI: Kích thước tệp tính bằng byte",
    )

    # AI-prep fields (NO model execution here - metadata only)
    extracted_text = Column(
        Text,
        nullable=True,
        doc="EN: Extracted text content for AI indexing; VI: Nội dung văn bản trích xuất",
    )

    detected_language = Column(
        String(10),
        nullable=True,
        default="unknown",
        doc="EN: Detected language code (en, vi, fr, etc.); VI: Mã ngôn ngữ được phát hiện",
    )

    confidence_score = Column(
        Float,
        nullable=True,
        default=0.0,
        doc="EN: AI confidence score for detection (0.0-1.0); VI: Điểm tự tin AI (0.0-1.0)",
    )

    model_version = Column(
        String(32),
        nullable=True,
        default="1.0",
        doc="EN: AI model version used (string only, no execution); VI: Phiên bản mô hình AI",
    )

    # Extraction metadata
    extraction_metadata = Column(
        JSON,
        nullable=True,
        default={},
        doc="EN: JSONB: OCR results, table structure, entities; VI: Kết quả OCR, cấu trúc bảng",
    )

    # Timestamps
    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        doc="EN: Ingestion timestamp; VI: Thời gian nhập",
    )

    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        doc="EN: Last update timestamp; VI: Lần cập nhật cuối",
    )

    ingestion_batch_id = Column(
        UUID(as_uuid=True),
        nullable=True,
        doc="EN: Batch ID for grouped ingestions (folder watch, email fetch); VI: ID lô nhập",
    )

    status = Column(
        String(32),
        nullable=False,
        default="pending",
        doc="EN: Status (pending|indexed|ready_for_ai|failed); VI: Trạng thái xử lý",
    )

    error_message = Column(
        Text,
        nullable=True,
        doc="EN: Error message if processing failed; VI: Thông báo lỗi nếu xử lý thất bại",
    )

    # Table constraints
    __table_args__ = (
        # Unique constraint for idempotency: (source_type, checksum)
        # Prevents duplicate ingestion of same file from same source
        UniqueConstraint(
            "source_type",
            "checksum",
            name="uq_ingestion_source_checksum",
        ),

        # Check constraint: confidence_score 0.0-1.0
        CheckConstraint(
            "confidence_score >= 0.0 AND confidence_score <= 1.0",
            name="ck_confidence_score_range",
        ),

        # Indexes for optimal query performance
        # Index 1: user_id (query by current user's ingestions)
        Index(
            "ix_ingestion_metadata_user_id",
            "user_id",
        ),

        # Index 2: created_at (recent ingestions, audit trail)
        Index(
            "ix_ingestion_metadata_created_at",
            "created_at",
        ),

        # Index 3: source_type (group by ingestion source)
        Index(
            "ix_ingestion_metadata_source_type",
            "source_type",
        ),

        # Index 4: status (find pending, failed, indexed records)
        Index(
            "ix_ingestion_metadata_status",
            "status",
        ),

        # Index 5: confidence_score (filter high-confidence extractions)
        Index(
            "ix_ingestion_metadata_confidence_score",
            "confidence_score",
        ),

        # Index 6: composite (user_id, created_at) for fast user-scoped audit
        Index(
            "ix_ingestion_metadata_user_created",
            "user_id",
            "created_at",
        ),

        # Index 7: ingestion_batch_id (retrieve batch members)
        Index(
            "ix_ingestion_metadata_batch_id",
            "ingestion_batch_id",
        ),

        # Index 8: (source_type, checksum) - deduplication lookup
        Index(
            "ix_ingestion_metadata_dedup",
            "source_type",
            "checksum",
        ),

        # Index 9: detected_language (linguistic partitioning for AI)
        Index(
            "ix_ingestion_metadata_language",
            "detected_language",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<IngestionMetadata(id={self.id}, user={self.user_id}, "
            f"source={self.source_type}, status={self.status})>"
        )