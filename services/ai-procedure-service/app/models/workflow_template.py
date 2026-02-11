# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/models/workflow_template.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): datetime, uuid, sqlalchemy, sqlalchemy.dialects.postgresql, app.core.db.session
# Imports (VI): datetime, uuid, sqlalchemy, sqlalchemy.dialects.postgresql, app.core.db.session
# Functions (EN): none
# Functions (VI): none
# Classes (EN): WorkflowTemplate
# Classes (VI): WorkflowTemplate
# Variables (EN): __all__
# Variables (VI): __all__
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/ai-procedure-service/app/models/workflow_template.py

Purpose (EN):
SQLAlchemy model for workflow templates that describe AI-generated or human-configured steps for business license procedures.

Purpose (VI):
Mô hình SQLAlchemy cho mẫu quy trình mô tả các bước do AI tạo hoặc do con người cấu hình cho thủ tục giấy phép kinh doanh.

Status: NEW FILE
"""

# Import (EN): datetime manages timestamp fields; UUID provides unique identifiers
# Import (VI): datetime quản lý trường mốc thời gian; UUID cung cấp định danh duy nhất
from datetime import datetime
from uuid import uuid4

# Import (EN): JSON type for structured workflow steps storage
# Import (VI): Kiểu JSON để lưu trữ cấu trúc bước quy trình
from sqlalchemy import Column, DateTime, String, Text, JSON

# Import (EN): GUID/UUID primary key handling in SQLAlchemy
# Import (VI): Quản lý khóa chính GUID/UUID trong SQLAlchemy
from sqlalchemy.dialects.postgresql import UUID

# Import (EN): Base provides declarative base class for ORM models
# Import (VI): Base cung cấp lớp cơ sở khai báo cho mô hình ORM
from app.core.db.session import Base


class WorkflowTemplate(Base):
    """
    EN:
    - Purpose: Persist workflow templates that map procedure codes to ordered steps
    - Inputs: Assigned by SQLAlchemy when constructing instances
    - Outputs: Database rows representing workflow templates
    - Side Effects: Writes/updates rows in the workflow_templates table

    VI:
    - Mục đích: Lưu mẫu quy trình ánh xạ mã thủ tục tới các bước theo thứ tự
    - Đầu vào: Được SQLAlchemy gán khi tạo instance
    - Đầu ra: Các bản ghi cơ sở dữ liệu biểu diễn mẫu quy trình
    - Tác dụng phụ: Ghi/cập nhật bản ghi trong bảng workflow_templates
    """

    __tablename__ = "workflow_templates"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        nullable=False,
        comment="Primary key / Khóa chính"
    )
    procedure_code = Column(
        String(100),
        nullable=False,
        index=True,
        comment="Procedure code this workflow belongs to / Mã thủ tục"
    )
    name = Column(
        String(255),
        nullable=False,
        comment="Workflow name / Tên quy trình"
    )
    description = Column(
        Text,
        nullable=True,
        comment="Workflow description / Mô tả quy trình"
    )
    steps = Column(
        JSON,
        nullable=False,
        comment="Ordered steps with titles, owners, and SLA / Danh sách bước có tiêu đề, người phụ trách và SLA"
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


__all__ = ["WorkflowTemplate"]
