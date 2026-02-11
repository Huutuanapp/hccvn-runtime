# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/services/workflow_service.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, sqlalchemy.orm, app.models.workflow_template, app.models.training_data, app.schemas.workflow_schema
# Imports (VI): typing, sqlalchemy.orm, app.models.workflow_template, app.models.training_data, app.schemas.workflow_schema
# Functions (EN): none
# Functions (VI): none
# Classes (EN): WorkflowService
# Classes (VI): WorkflowService
# Variables (EN): __all__
# Variables (VI): __all__
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/ai-procedure-service/app/services/workflow_service.py

Purpose (EN):
Manage workflow templates and training data for AI-guided procedures.

Purpose (VI):
Quản lý mẫu quy trình và dữ liệu huấn luyện cho thủ tục được AI hỗ trợ.

Status: NEW FILE
"""

# Import (EN): typing for optional returns and lists
# Import (VI): typing cho giá trị trả về và danh sách tùy chọn
from typing import List, Optional

# Import (EN): Session provides database operations
# Import (VI): Session cung cấp thao tác cơ sở dữ liệu
from sqlalchemy.orm import Session

# Import (EN): ORM models for workflow templates and training data
# Import (VI): Mô hình ORM cho mẫu quy trình và dữ liệu huấn luyện
from app.models.workflow_template import WorkflowTemplate
from app.models.training_data import TrainingData

# Import (EN): Schemas for request/response transformation
# Import (VI): Schema cho chuyển đổi yêu cầu/phản hồi
from app.schemas.workflow_schema import (
    WorkflowTemplateCreate,
    WorkflowTemplateResponse,
    TrainingDataCreate,
    TrainingDataResponse,
)


class WorkflowService:
    """
    EN:
    - Purpose: CRUD operations for workflow templates and training samples
    - Inputs: SQLAlchemy session plus schema payloads
    - Outputs: Persisted ORM objects mapped to response schemas
    - Side Effects: Database writes

    VI:
    - Mục đích: Thao tác CRUD cho mẫu quy trình và mẫu huấn luyện
    - Đầu vào: phiên SQLAlchemy cùng payload schema
    - Đầu ra: Đối tượng ORM được lưu ánh xạ sang schema phản hồi
    - Tác dụng phụ: Ghi cơ sở dữ liệu
    """

    def create_template(self, db: Session, payload: WorkflowTemplateCreate) -> WorkflowTemplateResponse:
        template = WorkflowTemplate(
            procedure_code=payload.procedure_code,
            name=payload.name,
            description=payload.description,
            steps=payload.steps,
        )
        db.add(template)
        db.commit()
        db.refresh(template)
        return WorkflowTemplateResponse(
            id=str(template.id),
            procedure_code=template.procedure_code,
            name=template.name,
            description=template.description,
            steps=template.steps,
        )

    def list_templates(self, db: Session, procedure_code: Optional[str] = None) -> List[WorkflowTemplateResponse]:
        query = db.query(WorkflowTemplate)
        if procedure_code:
            query = query.filter(WorkflowTemplate.procedure_code == procedure_code)
        templates = query.all()
        return [
            WorkflowTemplateResponse(
                id=str(item.id),
                procedure_code=item.procedure_code,
                name=item.name,
                description=item.description,
                steps=item.steps,
            )
            for item in templates
        ]

    def add_training_sample(self, db: Session, payload: TrainingDataCreate) -> TrainingDataResponse:
        sample = TrainingData(
            document_id=payload.document_id,
            procedure_code=payload.procedure_code,
            labels=payload.labels,
            quality_score=payload.quality_score,
        )
        db.add(sample)
        db.commit()
        db.refresh(sample)
        return TrainingDataResponse(
            id=str(sample.id),
            document_id=sample.document_id,
            procedure_code=sample.procedure_code,
            labels=sample.labels,
            quality_score=sample.quality_score,
        )

    def list_training_samples(self, db: Session, procedure_code: Optional[str] = None) -> List[TrainingDataResponse]:
        query = db.query(TrainingData)
        if procedure_code:
            query = query.filter(TrainingData.procedure_code == procedure_code)
        samples = query.all()
        return [
            TrainingDataResponse(
                id=str(item.id),
                document_id=item.document_id,
                procedure_code=item.procedure_code,
                labels=item.labels,
                quality_score=item.quality_score,
            )
            for item in samples
        ]


__all__ = ["WorkflowService"]