# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/models/user_feedback.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): datetime, uuid, sqlalchemy, sqlalchemy.dialects.postgresql, app.core.db.session
# Imports (VI): datetime, uuid, sqlalchemy, sqlalchemy.dialects.postgresql, app.core.db.session
# Functions (EN): none
# Functions (VI): none
# Classes (EN): UserFeedback
# Classes (VI): UserFeedback
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/ai-procedure-service/app/models/user_feedback.py

Purpose: Capture human feedback on AI predictions for continuous improvement
EN: User feedback on document classifications, procedure predictions, etc.
VI: Phản hồi người dùng về phân loại tài liệu, dự đoán thủ tục, v.v.

DESIGN:
- Feedback is IMMUTABLE (append-only)
- User indicates correct/incorrect
- Links back to original prediction
- Used for dataset building
- Enables human-in-the-loop validation
"""

from datetime import datetime
from uuid import uuid4
from sqlalchemy import Column, String, DateTime, JSON, Boolean, Index, Text, Integer
from sqlalchemy.dialects.postgresql import UUID
from app.core.db.session import Base


class UserFeedback(Base):
    """
    EN: Immutable feedback on AI predictions for training dataset construction
    VI: Phản hồi bất biến về dự đoán AI để xây dựng tập dữ liệu huấn luyện
    
    FIELDS:
    - record_id: Reference to original prediction (document ID, procedure ID, etc.)
    - user_id: User providing feedback
    - feedback_label: correct | incorrect | partial | unclear
    - confidence: User's confidence in the feedback (0-1)
    - notes: Optional additional comments
    - created_at: When feedback was provided (immutable)
    """
    
    __tablename__ = "user_feedback"
    
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        nullable=False,
        comment="Primary key / Khóa chính"
    )
    
    record_id = Column(
        String(255),
        nullable=False,
        index=True,
        comment="ID of record being evaluated (document_id, procedure_id) / ID của bản ghi"
    )
    
    record_type = Column(
        String(50),
        nullable=False,
        index=True,
        comment="Type: document, procedure, classification / Loại bản ghi"
    )
    
    user_id = Column(
        UUID(as_uuid=True),
        nullable=False,
        index=True,
        comment="User providing feedback / Người dùng cung cấp phản hồi"
    )
    
    # ========== FEEDBACK CONTENT ==========
    feedback_label = Column(
        String(50),
        nullable=False,
        index=True,
        comment="Label: correct | incorrect | partial | unclear | needs_review"
    )
    
    confidence = Column(
        Integer,
        nullable=False,
        default=100,
        comment="User's confidence in feedback (0-100) / Độ tin cậy phản hồi"
    )
    
    # ========== OPTIONAL DETAILS ==========
    predicted_value = Column(
        JSON,
        nullable=True,
        comment="Original AI prediction / Dự đoán AI gốc"
    )
    
    correct_value = Column(
        JSON,
        nullable=True,
        comment="Correct value if feedback_label='incorrect' / Giá trị đúng"
    )
    
    notes = Column(
        Text,
        nullable=True,
        comment="Human-readable explanation / Giải thích chi tiết"
    )
    
    # ========== AUDIT TRAIL ==========
    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
        comment="Feedback timestamp (immutable) / Thời điểm phản hồi"
    )
    
    # ========== PROCESSING ==========
    included_in_dataset_version = Column(
        String(50),
        nullable=True,
        index=True,
        comment="Dataset version that included this feedback / Phiên bản tập dữ liệu"
    )
    
    model_version_trained_with = Column(
        String(50),
        nullable=True,
        comment="Model version trained with this feedback / Mô hình sử dụng phản hồi này"
    )
    
    # ========== INDEXES ==========
    __table_args__ = (
        Index('ix_feedback_record', 'record_id', 'record_type'),
        Index('ix_feedback_user', 'user_id'),
        Index('ix_feedback_label', 'feedback_label'),
        Index('ix_feedback_created', 'created_at'),
        Index('ix_feedback_dataset', 'included_in_dataset_version'),
    )
    
    def __repr__(self):
        return f"<UserFeedback({self.record_id}, {self.feedback_label}, user={self.user_id})>"
    
    def to_dict(self):
        """Convert to dictionary for JSON serialization."""
        return {
            "id": str(self.id),
            "record_id": self.record_id,
            "record_type": self.record_type,
            "user_id": str(self.user_id),
            "feedback_label": self.feedback_label,
            "confidence": self.confidence,
            "predicted_value": self.predicted_value,
            "correct_value": self.correct_value,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "included_in_dataset_version": self.included_in_dataset_version,
            "model_version_trained_with": self.model_version_trained_with,
        }
