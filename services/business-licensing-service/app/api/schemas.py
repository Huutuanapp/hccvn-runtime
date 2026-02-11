# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/api/schemas.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, uuid, datetime, pydantic, app.services.state_machine_service
# Imports (VI): typing, uuid, datetime, pydantic, app.services.state_machine_service
# Functions (EN): none
# Functions (VI): none
# Classes (EN): CreateProcedureRequest, UpdateProcedureRequest, ChangeStatusRequest, ProcedureResponse, ValidationErrorDetail, ErrorResponse, ProcedureListResponse, CreateReviewTaskRequest, ReviewDecisionRequest, ReviewTaskResponse, ReviewQueueResponse
# Classes (VI): CreateProcedureRequest, UpdateProcedureRequest, ChangeStatusRequest, ProcedureResponse, ValidationErrorDetail, ErrorResponse, ProcedureListResponse, CreateReviewTaskRequest, ReviewDecisionRequest, ReviewTaskResponse, ReviewQueueResponse
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File: services/business-licensing-service/app/api/schemas.py
# PHASE 7 – API LAYER (ROUTERS ONLY)
# PYDANTIC SCHEMAS FOR REQUEST/RESPONSE VALIDATION

"""
API Schemas
Schemas API

Pydantic models for HTTP request/response validation.
Các model Pydantic để xác thực yêu cầu/phản hồi HTTP.

Defines contract between client and API.
Xác định hợp đồng giữa client và API.
"""

from typing import Dict, List, Any, Optional
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict

from app.services.state_machine_service import ActorType


class CreateProcedureRequest(BaseModel):
    """
    Request schema for creating new procedure.
    Schema yêu cầu để tạo thủ tục mới.
    """
    procedure_code: str = Field(..., description="Procedure type code / Mã loại thủ tục")
    request_id: UUID = Field(..., description="Unique request identifier / Định danh yêu cầu duy nhất")
    payload: Dict[str, Any] = Field(..., description="Business data payload / Dữ liệu nghiệp vụ")
    actor: Optional[str] = Field(default="AI", description="Actor creating procedure (AI/HUMAN/SYSTEM) / Tác nhân tạo thủ tục")


class UpdateProcedureRequest(BaseModel):
    """
    Request schema for updating procedure data.
    Schema yêu cầu để cập nhật dữ liệu thủ tục.
    """
    payload: Dict[str, Any] = Field(..., description="Updated business data / Dữ liệu nghiệp vụ cập nhật")


class ChangeStatusRequest(BaseModel):
    """
    Request schema for changing procedure status.
    Schema yêu cầu để thay đổi trạng thái thủ tục.
    """
    new_status: str = Field(..., description="Target status / Trạng thái đích")
    actor: Optional[str] = Field(default="AI", description="Actor performing transition (AI/HUMAN/SYSTEM) / Tác nhân thực hiện chuyển đổi")


class ProcedureResponse(BaseModel):
    """
    Response schema for procedure data.
    Schema phản hồi cho dữ liệu thủ tục.
    """
    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(..., description="Procedure identifier / Định danh thủ tục")
    request_id: UUID = Field(..., description="Request identifier / Định danh yêu cầu")
    procedure_code: str = Field(..., description="Procedure type code / Mã loại thủ tục")
    status: str = Field(..., description="Current status / Trạng thái hiện tại")
    payload: Dict[str, Any] = Field(..., description="Business data / Dữ liệu nghiệp vụ")
    created_at: datetime = Field(..., description="Creation timestamp / Thời điểm tạo")
    updated_at: datetime = Field(..., description="Last update timestamp / Thời điểm cập nhật cuối")


class ValidationErrorDetail(BaseModel):
    """
    Validation error detail.
    Chi tiết lỗi xác thực.
    """
    field: str = Field(..., description="Field name / Tên trường")
    message: str = Field(..., description="Error message / Thông báo lỗi")
    code: str = Field(..., description="Error code / Mã lỗi")


class ErrorResponse(BaseModel):
    """
    Error response schema.
    Schema phản hồi lỗi.
    """
    message: str = Field(..., description="Error message / Thông báo lỗi")
    code: str = Field(..., description="Error code / Mã lỗi")
    errors: Optional[List[ValidationErrorDetail]] = Field(default=None, description="Validation errors / Lỗi xác thực")


class ProcedureListResponse(BaseModel):
    """
    Response schema for list of procedures.
    Schema phản hồi cho danh sách thủ tục.
    """
    count: int = Field(..., description="Number of procedures / Số lượng thủ tục")
    procedures: List[ProcedureResponse] = Field(..., description="List of procedures / Danh sách thủ tục")


# ============================================================================
# HITL REVIEW SCHEMAS (PHASE 6)
# ============================================================================


class CreateReviewTaskRequest(BaseModel):
    """
    Request schema for creating a review task.
    Schema yêu cầu để tạo nhiệm vụ rà soát.
    """

    procedure_id: UUID = Field(..., description="Procedure identifier / Định danh thủ tục")
    procedure_code: str = Field(..., description="Procedure type code / Mã loại thủ tục")


class ReviewDecisionRequest(BaseModel):
    """
    Request schema for final human decision.
    Schema yêu cầu cho quyết định cuối cùng của con người.
    """

    decision: str = Field(..., description="Decision action (APPROVED/REJECTED) / Hành động quyết định")
    reason: str = Field(..., description="Mandatory reason / Lý do bắt buộc")


class ReviewTaskResponse(BaseModel):
    """
    Response schema for review task.
    Schema phản hồi cho nhiệm vụ rà soát.
    """

    id: UUID = Field(..., description="Review task ID / ID nhiệm vụ rà soát")
    procedure_id: UUID = Field(..., description="Procedure ID / ID thủ tục")
    procedure_code: str = Field(..., description="Procedure type code / Mã loại thủ tục")
    status: str = Field(..., description="Task status / Trạng thái nhiệm vụ")
    sla_due_at: datetime = Field(..., description="SLA due time / Thời hạn SLA")
    created_at: datetime = Field(..., description="Creation timestamp / Thời điểm tạo")
    updated_at: datetime = Field(..., description="Last update timestamp / Thời điểm cập nhật cuối")
    decision_action: Optional[str] = Field(default=None, description="Final decision / Quyết định cuối")
    decision_reason: Optional[str] = Field(default=None, description="Decision reason / Lý do quyết định")
    decided_by_role: Optional[str] = Field(default=None, description="Role of decider / Vai trò người quyết định")


class ReviewQueueResponse(BaseModel):
    """
    Response schema for review queue list.
    Schema phản hồi cho danh sách hàng đợi rà soát.
    """

    count: int = Field(..., description="Number of tasks / Số nhiệm vụ")
    tasks: List[ReviewTaskResponse] = Field(..., description="Queue items / Mục hàng đợi")