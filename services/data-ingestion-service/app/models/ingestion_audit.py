# ============================================
# File: hccvn-runtime/services/data-ingestion-service/app/models/ingestion_audit.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): uuid, datetime, sqlalchemy, sqlalchemy.dialects.postgresql, app.core.database
# Imports (VI): uuid, datetime, sqlalchemy, sqlalchemy.dialects.postgresql, app.core.database
# Functions (EN): none
# Functions (VI): none
# Classes (EN): IngestionAudit
# Classes (VI): IngestionAudit
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: app/models/ingestion_audit.py
Purpose: Append-only audit log model for ingestion events
EN: Immutable audit trail for compliance and debugging
VI: Nhật ký kiểm toán bất biến để tuân thủ và gỡ lỗi
"""

import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, UUID, DateTime, Integer, Index, Text
)
from sqlalchemy.dialects.postgresql import JSON

from app.core.database import Base


class IngestionAudit(Base):
    """
    EN: Immutable append-only audit log for ingestion events
    
    Purpose:
    - Record every ingestion action (start, progress, complete, deduplicate, error)
    - Enable audit trail for compliance (no updates/deletes)
    - Track performance metrics (duration, throughput, errors)
    - Support troubleshooting and root cause analysis
    
    VI: Nhật ký kiểm toán bất biến để ghi lại tất cả các sự kiện nhập
    """

    __tablename__ = "ingestion_audit"

    # Primary key
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        doc="EN: Unique audit log ID; VI: ID nhật ký kiểm toán duy nhất",
    )

    # Event metadata
    event_type = Column(
        String(32),
        nullable=False,
        doc="EN: Event type (start|chunk|complete|duplicate|error|deduplicate); VI: Loại sự kiện",
    )

    user_id = Column(
        UUID(as_uuid=True),
        nullable=False,
        doc="EN: User initiating the event; VI: Người dùng bắt đầu sự kiện",
    )

    ingestion_id = Column(
        UUID(as_uuid=True),
        nullable=False,
        doc="EN: Reference to IngestionMetadata record; VI: Tham chiếu đến bản ghi nhập",
    )

    # Event details
    source_type = Column(
        String(32),
        nullable=False,
        doc="EN: Source type (folder|email|rest_api); VI: Loại nguồn",
    )

    source_path = Column(
        String(1024),
        nullable=False,
        doc="EN: Source file path or email ID; VI: Đường dẫn file hoặc ID email",
    )

    filename = Column(
        String(1024),
        nullable=False,
        doc="EN: Original filename; VI: Tên tệp gốc",
    )

    # Performance metrics
    bytes_processed = Column(
        Integer,
        nullable=True,
        doc="EN: Bytes processed in this event; VI: Byte được xử lý",
    )

    duration_ms = Column(
        Integer,
        nullable=True,
        doc="EN: Event duration in milliseconds; VI: Thời gian sự kiện (ms)",
    )

    # Event outcome
    status = Column(
        String(32),
        nullable=False,
        doc="EN: Status (success|failure|duplicate|in_progress); VI: Trạng thái",
    )

    message = Column(
        Text,
        nullable=True,
        doc="EN: Event message (error details, duplicate reason, etc.); VI: Thông báo sự kiện",
    )

    # Context metadata (JSONB for flexibility)
    context = Column(
        JSON,
        nullable=True,
        default={},
        doc="EN: JSONB: Additional context (language, confidence, batch_id, etc.); VI: Bối cảnh bổ sung",
    )

    # Immutable timestamp (created_at only, no updates)
    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        doc="EN: Audit log creation timestamp (immutable); VI: Thời gian tạo nhật ký",
    )

    # Table configuration
    __table_args__ = (
        # Indexes for efficient querying
        # Index 1: user_id (audit trail by user)
        Index(
            "ix_ingestion_audit_user_id",
            "user_id",
        ),

        # Index 2: created_at (recent events, timeline queries)
        Index(
            "ix_ingestion_audit_created_at",
            "created_at",
        ),

        # Index 3: ingestion_id (all events for specific ingestion)
        Index(
            "ix_ingestion_audit_ingestion_id",
            "ingestion_id",
        ),

        # Index 4: event_type (filter by event type for analysis)
        Index(
            "ix_ingestion_audit_event_type",
            "event_type",
        ),

        # Index 5: status (find failures, duplicates, in-progress)
        Index(
            "ix_ingestion_audit_status",
            "status",
        ),

        # Index 6: (user_id, created_at) composite for user timeline
        Index(
            "ix_ingestion_audit_user_created",
            "user_id",
            "created_at",
        ),

        # Index 7: (ingestion_id, event_type) for event sequence analysis
        Index(
            "ix_ingestion_audit_ingestion_event",
            "ingestion_id",
            "event_type",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<IngestionAudit(id={self.id}, user={self.user_id}, "
            f"event={self.event_type}, status={self.status})>"
        )