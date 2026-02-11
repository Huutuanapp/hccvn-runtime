# ============================================
# File: hccvn-runtime/services/user-service/app/models/ai_learning_state.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): datetime, uuid, sqlalchemy, app.core.database
# Imports (VI): datetime, uuid, sqlalchemy, app.core.database
# Functions (EN): none
# Functions (VI): none
# Classes (EN): AILearningState
# Classes (VI): AILearningState
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/user-service/app/models/ai_learning_state.py
Purpose: SQLAlchemy ORM model for AI learning feedback state
EN: Stores AI context, confidence scores, and learning feedback per user
VI: Lưu trữ bối cảnh AI, điểm tự tin và phản hồi học tập theo người dùng

DESIGN:
- One record per user (unique user_id)
- JSONB for flexible AI context storage
- Confidence score for model prediction quality
- Version tracking for AI model updates
"""

from datetime import datetime
from uuid import UUID
from sqlalchemy import Column, String, DateTime, Index, Uuid, Float, JSON, CheckConstraint
from app.core.database import Base


class AILearningState(Base):
    """
    EN: AI learning state and feedback for user-specific AI model personalization.
    VI: Trạng thái học tập AI và phản hồi cho cá nhân hóa mô hình AI theo người dùng.
    
    PURPOSE:
    - Store user-specific AI context (preferences, patterns, feedback history)
    - Track AI model confidence in predictions for this user
    - Maintain version info for AI model updates
    - Enable personalized AI responses based on user behavior
    
    DESIGN:
    - One record per user (unique constraint on user_id)
    - JSONB ai_context for flexible, schema-less storage
    - confidence_score: 0.0-1.0 indicating model certainty
    - last_feedback: timestamp of most recent user feedback
    - model_version: AI model version used for this context
    - updated_at: last update timestamp
    
    TYPICAL ai_context:
    {
        "preferred_language": "vi",
        "procedure_preferences": ["registration", "amendment"],
        "feedback_history": [
            {"feedback_id": "...", "rating": 5, "comment": "..."}
        ],
        "interaction_patterns": {...}
    }
    """
    
    __tablename__ = "ai_learning_states"
    
    # EN: Primary key - User ID from auth-service (unique one-to-one)
    # VI: Khóa chính - ID người dùng từ auth-service (một-một duy nhất)
    user_id = Column(
        Uuid(as_uuid=True),
        primary_key=True,
        nullable=False,
        doc="EN: Unique user ID from auth-service; VI: ID người dùng duy nhất từ auth-service"
    )
    
    # EN: AI model confidence score (0.0-1.0)
    # VI: Điểm tự tin của mô hình AI (0.0-1.0)
    confidence_score = Column(
        Float,
        nullable=False,
        default=0.5,
        doc="EN: AI model confidence in predictions for this user (0.0-1.0); VI: Độ tự tin của mô hình AI"
    )
    
    # EN: Timestamp of last user feedback
    # VI: Thời điểm phản hồi cuối cùng của người dùng
    last_feedback = Column(
        DateTime,
        nullable=True,
        doc="EN: Timestamp of most recent user feedback on AI result; VI: Thời điểm phản hồi cuối cùng"
    )
    
    # EN: AI model version identifier
    # VI: Định danh phiên bản mô hình AI
    model_version = Column(
        String(50),
        nullable=False,
        default="1.0",
        doc="EN: Version of AI model (e.g., '1.0', '1.1'); VI: Phiên bản mô hình AI"
    )
    
    # EN: User-specific AI context in JSONB format
    # VI: Bối cảnh AI cụ thể người dùng dưới dạng JSONB
    # Flexible schema: preferences, feedback history, interaction patterns, etc.
    ai_context = Column(
        JSON,
        nullable=False,
        default=dict,
        doc="""EN: User-specific AI context (preferences, feedback history, etc.)
VI: Bối cảnh AI cụ thể người dùng (sở thích, lịch sử phản hồi, v.v.)"""
    )
    
    # EN: State creation timestamp (immutable)
    # VI: Thời điểm tạo trạng thái (bất biến)
    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        doc="EN: State creation timestamp; VI: Thời điểm tạo trạng thái"
    )
    
    # EN: Last update timestamp
    # VI: Thời điểm cập nhật lần cuối
    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        doc="EN: Last update timestamp; VI: Thời điểm cập nhật lần cuối"
    )
    
    # EN: Define table indexes for query performance
    # VI: Định nghĩa chỉ mục bảng để tối ưu hóa hiệu suất truy vấn
    __table_args__ = (
        Index('ix_ai_learning_states_user_id', 'user_id', unique=True),
        Index('ix_ai_learning_states_confidence_score', 'confidence_score'),
        Index('ix_ai_learning_states_model_version', 'model_version'),
        Index('ix_ai_learning_states_updated_at', 'updated_at'),
        CheckConstraint('confidence_score >= 0.0 AND confidence_score <= 1.0', name='ck_ai_confidence_score_range'),
    )
    
    def __repr__(self) -> str:
        """EN: String representation; VI: Biểu diễn chuỗi"""
        return f"<AILearningState(user_id={self.user_id}, confidence={self.confidence_score}, model_v={self.model_version})>"