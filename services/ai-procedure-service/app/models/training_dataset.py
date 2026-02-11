# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/models/training_dataset.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): datetime, uuid, sqlalchemy, sqlalchemy.dialects.postgresql, app.core.db.session
# Imports (VI): datetime, uuid, sqlalchemy, sqlalchemy.dialects.postgresql, app.core.db.session
# Functions (EN): none
# Functions (VI): none
# Classes (EN): TrainingDataset
# Classes (VI): TrainingDataset
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/ai-procedure-service/app/models/training_dataset.py

Purpose: Version control for training datasets used in model development
EN: Tracks which feedback + ingested data was used for each training dataset
VI: Theo dõi phản hồi + dữ liệu được nhập cho mỗi tập dữ liệu huấn luyện

DESIGN:
- VERSIONED datasets (v1, v2, v3...)
- DETERMINISTIC (reproducible from source data)
- AUDIT trail (shows what data was included)
- LINKED to models (which model trained on this dataset)
"""

from datetime import datetime
from uuid import uuid4
from sqlalchemy import Column, String, DateTime, JSON, Integer, Text, Index
from sqlalchemy.dialects.postgresql import UUID
from app.core.db.session import Base


class TrainingDataset(Base):
    """
    EN: Version registry for training datasets with composition and metrics
    VI: Đăng ký phiên bản cho tập dữ liệu huấn luyện
    
    FIELDS:
    - version: Dataset version (v1, v2, v3...)
    - data_composition: How many samples from each source
    - sample_count: Total samples in this dataset
    - feature_count: Number of features extracted
    - class_distribution: Distribution of labels/classes
    - created_at: When dataset was built
    - built_by: Which process/user created it
    - notes: Human notes about dataset
    """
    
    __tablename__ = "training_datasets"
    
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
        comment="Dataset version (v1, v2, v3) / Phiên bản tập dữ liệu"
    )
    
    # ========== DATA COMPOSITION ==========
    data_composition = Column(
        JSON,
        nullable=False,
        comment="""
        Source breakdown:
        {
            "ingested_documents": 500,
            "user_labeled_feedback": 150,
            "automated_validation": 50,
            "total_samples": 700
        }
        """
    )
    
    sample_count = Column(
        Integer,
        nullable=False,
        comment="Total samples in dataset / Tổng mẫu trong tập dữ liệu"
    )
    
    feature_count = Column(
        Integer,
        nullable=False,
        comment="Number of features extracted / Số tính năng trích xuất"
    )
    
    # ========== DATA CHARACTERISTICS ==========
    class_distribution = Column(
        JSON,
        nullable=False,
        comment="""
        Distribution of classes:
        {
            "procedure_a": 200,
            "procedure_b": 250,
            "procedure_c": 150,
            "procedure_d": 100
        }
        """
    )
    
    # ========== QUALITY METRICS ==========
    quality_metrics = Column(
        JSON,
        nullable=True,
        comment="""
        Data quality assessment:
        {
            "missing_values": 0.02,
            "outliers": 0.01,
            "duplicates": 5,
            "completeness": 0.98
        }
        """
    )
    
    # ========== AUDIT TRAIL ==========
    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
        comment="Dataset creation timestamp / Thời điểm tạo tập dữ liệu"
    )
    
    built_by = Column(
        String(100),
        nullable=False,
        comment="Process name: dataset_builder_job, manual, etc. / Quá trình xây dựng"
    )
    
    # ========== METADATA ==========
    dataset_path = Column(
        String(500),
        nullable=True,
        comment="S3 or filesystem path to parquet file / Đường dẫn tập dữ liệu"
    )
    
    feedback_query = Column(
        JSON,
        nullable=True,
        comment="""
        Query used to select feedback:
        {
            "feedback_labels": ["correct", "incorrect"],
            "min_confidence": 80,
            "date_range": "2025-01-01 to 2026-01-03",
            "feedback_count": 150
        }
        """
    )
    
    notes = Column(
        Text,
        nullable=True,
        comment="Human notes about this dataset / Ghi chú về tập dữ liệu"
    )
    
    # ========== PROCESSING ==========
    used_for_model_version = Column(
        String(50),
        nullable=True,
        index=True,
        comment="Model version trained on this dataset / Mô hình sử dụng tập này"
    )
    
    # ========== INDEXES ==========
    __table_args__ = (
        Index('ix_dataset_version', 'version'),
        Index('ix_dataset_created', 'created_at'),
        Index('ix_dataset_for_model', 'used_for_model_version'),
    )
    
    def __repr__(self):
        return f"<TrainingDataset({self.version}, {self.sample_count} samples)>"
    
    def to_dict(self):
        """Convert to dictionary for JSON serialization."""
        return {
            "version": self.version,
            "data_composition": self.data_composition,
            "sample_count": self.sample_count,
            "feature_count": self.feature_count,
            "class_distribution": self.class_distribution,
            "quality_metrics": self.quality_metrics,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "built_by": self.built_by,
            "dataset_path": self.dataset_path,
            "feedback_query": self.feedback_query,
            "notes": self.notes,
            "used_for_model_version": self.used_for_model_version,
        }
