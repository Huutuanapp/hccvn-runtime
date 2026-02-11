# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/models/training_data.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): datetime, uuid, sqlalchemy, sqlalchemy.dialects.postgresql, app.core.db.session
# Imports (VI): datetime, uuid, sqlalchemy, sqlalchemy.dialects.postgresql, app.core.db.session
# Functions (EN): none
# Functions (VI): none
# Classes (EN): TrainingData
# Classes (VI): TrainingData
# Variables (EN): __all__
# Variables (VI): __all__
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/ai-procedure-service/app/models/training_data.py

Purpose (EN):
SQLAlchemy model storing labeled training samples for AI workflow and classification improvements.

Purpose (VI):
Mô hình SQLAlchemy lưu mẫu huấn luyện có nhãn để cải thiện AI phân loại và quy trình.

Status: NEW FILE
"""

# Import (EN): datetime provides timestamp tracking; uuid4 creates unique identifiers
# Import (VI): datetime cung cấp theo dõi thời gian; uuid4 tạo định danh duy nhất
from datetime import datetime
from uuid import uuid4

# Import (EN): Column definitions for SQLAlchemy ORM
# Import (VI): Định nghĩa cột cho ORM SQLAlchemy
from sqlalchemy import Column, DateTime, String, Text, JSON, Float

# Import (EN): UUID type for PostgreSQL-compatible primary keys
# Import (VI): Kiểu UUID cho khóa chính tương thích PostgreSQL
from sqlalchemy.dialects.postgresql import UUID

# Import (EN): Base declarative class for SQLAlchemy models
# Import (VI): Lớp khai báo cơ sở cho mô hình SQLAlchemy
from app.core.db.session import Base


class TrainingData(Base):
    """
    EN:
    - Purpose: Persist training samples linking documents, labels, and outcomes
    - Inputs: Provided by service layer when saving labeled examples
    - Outputs: Rows in training_data table available for offline training
    - Side Effects: Inserts/updates database rows

    VI:
    - Mục đích: Lưu mẫu huấn luyện liên kết tài liệu, nhãn và kết quả
    - Đầu vào: Cung cấp từ lớp dịch vụ khi lưu ví dụ có nhãn
    - Đầu ra: Bản ghi trong bảng training_data sẵn cho huấn luyện offline
    - Tác dụng phụ: Thêm/cập nhật bản ghi cơ sở dữ liệu
    """

    __tablename__ = "training_data"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        nullable=False,
        comment="Primary key / Khóa chính"
    )
    document_id = Column(
        String(255),
        nullable=False,
        index=True,
        comment="Linked document identifier / Định danh tài liệu liên kết"
    )
    procedure_code = Column(
        String(100),
        nullable=False,
        index=True,
        comment="Procedure code label / Nhãn mã thủ tục"
    )
    labels = Column(
        JSON,
        nullable=False,
        comment="Structured labels and extracted fields / Nhãn cấu trúc và trường trích xuất"
    )
    quality_score = Column(
        Float,
        nullable=True,
        comment="Optional quality score for the sample / Điểm chất lượng tùy chọn"
    )
    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
        comment="Creation timestamp / Thời gian tạo"
    )
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
        comment="Last update timestamp / Thời gian cập nhật"
    )


__all__ = ["TrainingData"]
