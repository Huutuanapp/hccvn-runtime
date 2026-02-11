# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/api/workflow_training.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, sqlalchemy.orm, app.core.db.session, app.services.workflow_service, app.services.ai.workflow_trainer, app.schemas.workflow_schema
# Imports (VI): fastapi, sqlalchemy.orm, app.core.db.session, app.services.workflow_service, app.services.ai.workflow_trainer, app.schemas.workflow_schema
# Functions (EN): create_workflow_template, list_workflow_templates, submit_training_data, train_workflow
# Functions (VI): create_workflow_template, list_workflow_templates, submit_training_data, train_workflow
# Classes (EN): none
# Classes (VI): none
# Variables (EN): router, workflow_service, trainer
# Variables (VI): router, workflow_service, trainer
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/ai-procedure-service/app/api/workflow_training.py

Purpose (EN):
FastAPI routes for workflow template management and training data submission.

Purpose (VI):
Các tuyến FastAPI cho quản lý mẫu quy trình và gửi dữ liệu huấn luyện.

Status: NEW FILE
"""

# Import (EN): APIRouter/Depends for route definitions
# Import (VI): APIRouter/Depends cho định nghĩa tuyến
from fastapi import APIRouter, Depends

# Import (EN): Session handles DB operations
# Import (VI): Session xử lý thao tác DB
from sqlalchemy.orm import Session

# Import (EN): DB dependency yields sessions
# Import (VI): Dependency DB cung cấp phiên
from app.core.db.session import get_db

# Import (EN): Service orchestrating workflow CRUD and training data
# Import (VI): Dịch vụ điều phối CRUD quy trình và dữ liệu huấn luyện
from app.services.workflow_service import WorkflowService

# Import (EN): Trainer generates synthesized workflows (placeholder)
# Import (VI): Trainer tạo quy trình tổng hợp (mô phỏng)
from app.services.ai.workflow_trainer import WorkflowTrainer

# Import (EN): Schemas for request/response
# Import (VI): Schema cho yêu cầu/phản hồi
from app.schemas.workflow_schema import (
    WorkflowTemplateCreate,
    WorkflowTemplateResponse,
    TrainingDataCreate,
    TrainingDataResponse,
)

router = APIRouter(prefix="/workflows", tags=["workflows"])

workflow_service = WorkflowService()
trainer = WorkflowTrainer()


@router.post("", response_model=WorkflowTemplateResponse)
def create_workflow_template(payload: WorkflowTemplateCreate, db: Session = Depends(get_db)) -> WorkflowTemplateResponse:
    """
    EN:
    - Purpose: Persist a workflow template submitted by a user or AI
    - Inputs: WorkflowTemplateCreate payload
    - Outputs: WorkflowTemplateResponse
    - Side Effects: Writes to database

    VI:
    - Mục đích: Lưu mẫu quy trình do người dùng hoặc AI gửi
    - Đầu vào: payload WorkflowTemplateCreate
    - Đầu ra: WorkflowTemplateResponse
    - Tác dụng phụ: Ghi vào cơ sở dữ liệu
    """
    return workflow_service.create_template(db, payload)


@router.get("", response_model=list[WorkflowTemplateResponse])
def list_workflow_templates(procedure_code: str | None = None, db: Session = Depends(get_db)) -> list[WorkflowTemplateResponse]:
    """
    EN: List workflow templates filtered by procedure_code if provided.
    VI: Liệt kê mẫu quy trình, lọc theo procedure_code nếu có.
    """
    return workflow_service.list_templates(db, procedure_code=procedure_code)


@router.post("/training-data", response_model=TrainingDataResponse)
def submit_training_data(payload: TrainingDataCreate, db: Session = Depends(get_db)) -> TrainingDataResponse:
    """
    EN:
    - Purpose: Record a labeled training sample for future model improvements
    - Inputs: TrainingDataCreate
    - Outputs: TrainingDataResponse
    - Side Effects: Writes to database

    VI:
    - Mục đích: Ghi nhận mẫu huấn luyện có nhãn phục vụ cải thiện mô hình
    - Đầu vào: TrainingDataCreate
    - Đầu ra: TrainingDataResponse
    - Tác dụng phụ: Ghi vào cơ sở dữ liệu
    """
    return workflow_service.add_training_sample(db, payload)


@router.post("/train", response_model=WorkflowTemplateResponse)
def train_workflow(payloads: list[WorkflowTemplateCreate]) -> WorkflowTemplateResponse:
    """
    EN: Aggregate provided templates and return a synthesized workflow (mock).
    VI: Tổng hợp các template cung cấp và trả về quy trình tổng hợp (mô phỏng).
    """
    return trainer.train(payloads)
