# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/models/ai_model_version.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): datetime, uuid, sqlalchemy, sqlalchemy.dialects.postgresql, app.core.db.session
# Imports (VI): datetime, uuid, sqlalchemy, sqlalchemy.dialects.postgresql, app.core.db.session
# Functions (EN): none
# Functions (VI): none
# Classes (EN): AIModelVersion
# Classes (VI): AIModelVersion
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/ai-procedure-service/app/models/ai_model_version.py

Purpose: Version control and tracking for AI models in production
EN: Stores model versions with metrics, training info, and promotion status
VI: Lưu trữ phiên bản mô hình với số liệu, thông tin huấn luyện và trạng thái quảng bá

DESIGN PRINCIPLES:
- NO live model inference (data-ingestion only)
- VERSIONED models (v1, v2, ...)
- EXPLICIT promotion (human approval required)
- AUDIT trail (all changes tracked)
- DETERMINISTIC (reproducible training)
"""

from datetime import datetime
from uuid import uuid4
from sqlalchemy import Column, Integer, String, DateTime, Float, JSON, Boolean, Index, Text
from sqlalchemy.dialects.postgresql import UUID
from app.core.db.session import Base


class AIModelVersion(Base):
    """
    EN: Version registry for AI models with metrics and promotion status
    VI: Đăng ký phiên bản cho các mô hình AI với số liệu và trạng thái quảng bá
    
    FIELDS:
    - version: Model version number (v1, v2, v3, ...)
    - model_type: Type of model (procedure_classifier, document_analyzer, etc.)
    - trained_at: Timestamp of training completion
    - training_dataset_version: Version of dataset used for training
    - metrics: Performance metrics (accuracy, precision, recall, f1)
    - confidence_calibration: Confidence score calibration metrics
    - promoted: Whether this model is in production
    - promoted_at: When this model was promoted
    - promoted_by: User ID who approved promotion
    - is_active: Currently serving requests
    - notes: Human-readable notes about this version
    - created_at: Record creation timestamp
    """
    
    __tablename__ = "ai_model_versions"
    
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        nullable=False,
        comment="Primary key / Khóa chính"
    )
    
    version = Column(
        String(50),
        nullable=False,
        unique=True,
        index=True,
        comment="Model version (v1, v2, v3) / Phiên bản mô hình"
    )
    
    model_type = Column(
        String(100),
        nullable=False,
        index=True,
        comment="Type: procedure_classifier, document_analyzer / Loại mô hình"
    )
    
    trained_at = Column(
        DateTime,
        nullable=False,
        comment="Timestamp when training completed / Thời điểm huấn luyện hoàn thành"
    )
    
    training_dataset_version = Column(
        String(50),
        nullable=False,
        comment="Version of training dataset used (v1, v2) / Phiên bản tập dữ liệu"
    )
    
    # ========== PERFORMANCE METRICS ==========
    metrics = Column(
        JSON,
        nullable=False,
        comment="""
        Performance metrics as JSON:
        {
            "accuracy": 0.95,
            "precision": 0.93,
            "recall": 0.94,
            "f1": 0.9348,
            "auc_roc": 0.96,
            "samples_tested": 1000,
            "test_duration_seconds": 45.2
        }
        """
    )
    
    confidence_calibration = Column(
        JSON,
        nullable=False,
        comment="""
        Confidence calibration metrics:
        {
            "calibration_error": 0.02,
            "brier_score": 0.015,
            "expected_calibration_error": 0.018,
            "is_well_calibrated": true
        }
        """
    )
    
    # ========== PROMOTION STATUS ==========
    promoted = Column(
        Boolean,
        default=False,
        nullable=False,
        index=True,
        comment="True if this model is in production / Đúng nếu mô hình này trong sản xuất"
    )
    
    promoted_at = Column(
        DateTime,
        nullable=True,
        comment="Timestamp of promotion / Thời điểm quảng bá"
    )
    
    promoted_by = Column(
        UUID(as_uuid=True),
        nullable=True,
        comment="User ID who approved promotion / ID người dùng phê duyệt"
    )
    
    is_active = Column(
        Boolean,
        default=False,
        nullable=False,
        index=True,
        comment="True if serving predictions / Đúng nếu phục vụ dự đoán"
    )
    
    # ========== METADATA ==========
    model_path = Column(
        String(500),
        nullable=True,
        comment="S3 or filesystem path to model artifact / Đường dẫn đến mô hình"
    )
    
    training_notes = Column(
        Text,
        nullable=True,
        comment="Human-readable notes about training / Ghi chú về huấn luyện"
    )
    
    promotion_notes = Column(
        Text,
        nullable=True,
        comment="Human-readable notes about promotion decision / Ghi chú quyết định quảng bá"
    )
    
    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
        comment="Record creation timestamp / Thời điểm tạo bản ghi"
    )
    
    # ========== INDEXES ==========
    __table_args__ = (
        Index('ix_ai_models_version', 'version'),
        Index('ix_ai_models_type', 'model_type'),
        Index('ix_ai_models_promoted', 'promoted'),
        Index('ix_ai_models_active', 'is_active'),
        Index('ix_ai_models_trained_at', 'trained_at'),
    )
    
    def __repr__(self):
        status = "ACTIVE" if self.is_active else ("PROMOTED" if self.promoted else "CANDIDATE")
        return f"<AIModelVersion({self.version}, {self.model_type}, {status})>"
    
    def to_dict(self):
        """Convert to dictionary for JSON serialization."""
        return {
            "version": self.version,
            "model_type": self.model_type,
            "trained_at": self.trained_at.isoformat() if self.trained_at else None,
            "training_dataset_version": self.training_dataset_version,
            "metrics": self.metrics,
            "confidence_calibration": self.confidence_calibration,
            "promoted": self.promoted,
            "promoted_at": self.promoted_at.isoformat() if self.promoted_at else None,
            "is_active": self.is_active,
            "model_path": self.model_path,
            "training_notes": self.training_notes,
            "promotion_notes": self.promotion_notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
