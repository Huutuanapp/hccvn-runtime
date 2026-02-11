# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/schemas/workflow_schema.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pydantic, typing
# Imports (VI): pydantic, typing
# Functions (EN): none
# Functions (VI): none
# Classes (EN): WorkflowTemplateCreate, WorkflowTemplateResponse, TrainingDataCreate, TrainingDataResponse
# Classes (VI): WorkflowTemplateCreate, WorkflowTemplateResponse, TrainingDataCreate, TrainingDataResponse
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/ai-procedure-service/app/schemas/workflow_schema.py

Purpose (EN):
Schemas for workflow templates and training data management in the AI Procedure Service.

Purpose (VI):
Schema cho quản lý mẫu quy trình và dữ liệu huấn luyện trong Dịch vụ Thủ tục AI.

Status: NEW FILE
"""

# Import (EN): BaseModel/Field for Pydantic validation
# Import (VI): BaseModel/Field cho xác thực Pydantic
from pydantic import BaseModel, Field

# Import (EN): typing utilities for lists and optional values
# Import (VI): typing cho danh sách và giá trị tùy chọn
from typing import List, Dict, Any, Optional


class WorkflowTemplateCreate(BaseModel):
    """
    EN: Payload to create a workflow template.
    VI: Payload tạo mẫu quy trình.
    """

    procedure_code: str = Field(..., description="Procedure code this workflow supports")
    name: str = Field(..., description="Workflow display name")
    description: Optional[str] = Field(None, description="Workflow description")
    steps: List[Dict[str, Any]] = Field(default_factory=list, description="Ordered step definitions")


class WorkflowTemplateResponse(BaseModel):
    """
    EN: Response model for workflow template.
    VI: Model phản hồi cho mẫu quy trình.
    """

    id: Optional[str]
    procedure_code: str
    name: str
    description: Optional[str]
    steps: List[Dict[str, Any]]


class TrainingDataCreate(BaseModel):
    """
    EN: Payload to record a training sample.
    VI: Payload ghi nhận mẫu huấn luyện.
    """

    document_id: str
    procedure_code: str
    labels: Dict[str, Any]
    quality_score: Optional[float] = None


class TrainingDataResponse(BaseModel):
    """
    EN: Response model for training sample.
    VI: Model phản hồi cho mẫu huấn luyện.
    """

    id: str
    document_id: str
    procedure_code: str
    labels: Dict[str, Any]
    quality_score: Optional[float]