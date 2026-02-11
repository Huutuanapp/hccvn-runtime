# ============================================
# File: hccvn-runtime/services/user-service/app/models/user_behavior.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): datetime, uuid, sqlalchemy, app.core.database
# Imports (VI): datetime, uuid, sqlalchemy, app.core.database
# Functions (EN): none
# Functions (VI): none
# Classes (EN): UserBehavior
# Classes (VI): UserBehavior
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/user-service/app/models/user_behavior.py
Purpose: SQLAlchemy ORM model for user behavior tracking
EN: Append-only event log for user actions (web, API, ingestion)
VI: Nhật ký sự kiện chỉ ghi thêm cho hành động người dùng (web, API, ingestion)

DESIGN:
- Append-only (no updates, no deletes)
- JSONB metadata for flexible tracking
- Indexed for efficient querying
- Audit trail for compliance
"""

from datetime import datetime
from uuid import UUID, uuid4
from sqlalchemy import Column, String, DateTime, Index, Uuid, JSON, func
from app.core.database import Base


class UserBehavior(Base):
    """
    EN: Append-only event log for user actions and interactions.
    VI: Nhật ký sự kiện chỉ ghi thêm cho hành động và tương tác của người dùng.
    
    DESIGN PRINCIPLES:
    1. Append-only: New events only, no updates or deletes
    2. Immutable: created_at never changes
    3. Flexible: Metadata in JSONB for varied action types
    4. Traceable: Complete audit trail for compliance
    
    TYPICAL ACTIONS:
    - procedure_submitted: User submitted a procedure
    - file_uploaded: User uploaded a file
    - procedure_viewed: User viewed a procedure
    - feedback_submitted: User provided feedback
    - ai_result_reviewed: User reviewed AI processing result
    
    SOURCES:
    - web: Web UI access
    - api: Direct API call
    - ingestion: Data ingestion pipeline
    """
    
    __tablename__ = "user_behaviors"
    
    # EN: Primary key - Event ID (UUID)
    # VI: Khóa chính - ID sự kiện (UUID)
    id = Column(
        Uuid(as_uuid=True),
        primary_key=True,
        nullable=False,
        default=uuid4,
        doc="EN: Unique event ID; VI: ID sự kiện duy nhất"
    )
    
    # EN: User ID from auth-service
    # VI: ID người dùng từ auth-service
    user_id = Column(
        Uuid(as_uuid=True),
        nullable=False,
        doc="EN: User ID from auth-service; VI: ID người dùng từ auth-service"
    )
    
    # EN: Action type (procedure_submitted, file_uploaded, feedback_submitted, etc.)
    # VI: Loại hành động (procedure_submitted, file_uploaded, feedback_submitted, v.v.)
    action_type = Column(
        String(100),
        nullable=False,
        doc="EN: Type of user action; VI: Loại hành động người dùng"
    )
    
    # EN: Source of action (web, api, ingestion)
    # VI: Nguồn hành động (web, api, ingestion)
    source = Column(
        String(50),
        nullable=False,
        default="web",
        doc="EN: Source channel (web|api|ingestion); VI: Kênh nguồn (web|api|ingestion)"
    )
    
    # EN: Event metadata in JSONB format
    # VI: Siêu dữ liệu sự kiện dưới dạng JSONB
    # Typical structure: { "procedure_id": "...", "file_name": "...", "status": "..." }
    event_metadata = Column(
        JSON,
        nullable=True,
        default=dict,
        doc="EN: Flexible metadata as JSON (procedure_id, file_name, etc.); VI: Siêu dữ liệu linh hoạt"
    )
    
    # EN: Event creation timestamp (immutable, append-only)
    # VI: Thời điểm tạo sự kiện (bất biến, chỉ ghi thêm)
    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        doc="EN: Event creation timestamp (immutable); VI: Thời điểm tạo sự kiện (bất biến)"
    )
    
    # EN: Define table indexes for query performance
    # VI: Định nghĩa chỉ mục bảng để tối ưu hóa hiệu suất truy vấn
    __table_args__ = (
        Index('ix_user_behaviors_user_id', 'user_id'),
        Index('ix_user_behaviors_action_type', 'action_type'),
        Index('ix_user_behaviors_source', 'source'),
        Index('ix_user_behaviors_created_at', 'created_at'),
        Index('ix_user_behaviors_user_created', 'user_id', 'created_at'),
    )
    
    def __repr__(self) -> str:
        """EN: String representation; VI: Biểu diễn chuỗi"""
        return f"<UserBehavior(user_id={self.user_id}, action={self.action_type}, source={self.source})>"