# ============================================
# File: hccvn-runtime/services/ai-runtime-orchestrator/app/schemas/orchestrator_request.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pydantic, enum, typing
# Imports (VI): pydantic, enum, typing
# Functions (EN): none
# Functions (VI): none
# Classes (EN): ActorRole, RiskClass, OrchestratorRequest
# Classes (VI): ActorRole, RiskClass, OrchestratorRequest
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/ai-runtime-orchestrator/app/schemas/orchestrator_request.py

EN: Pydantic schema for AI Runtime Orchestrator input request.
Enforces strict contract: all fields mandatory.

VI: Lược đồ Pydantic cho yêu cầu đầu vào của Bộ Điều Phối Thời Gian Chạy AI.
Thực thi hợp đồng nghiêm ngặt: tất cả các trường bắt buộc.

Status: PRODUCTION READY
Authority: core/contracts/input.schema.yaml
"""

from pydantic import BaseModel, Field, UUID4, field_validator
from enum import Enum
from typing import Optional, Dict, Any


class ActorRole(str, Enum):
    """EN: Actor role enumeration / VI: Liệt kê vai trò tác nhân"""
    CITIZEN = "CITIZEN"
    OFFICER = "OFFICER"
    REVIEWER = "REVIEWER"
    SYSTEM = "SYSTEM"


class RiskClass(str, Enum):
    """EN: Risk classification / VI: Phân loại rủi ro"""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class OrchestratorRequest(BaseModel):
    """
    EN: Input contract for AI Runtime Orchestrator.
    
    MANDATORY: All fields are required. Missing any field = rejection.
    
    VI: Hợp đồng đầu vào cho Bộ Điều Phối Thời Gian Chạy AI.
    
    BẮT BUỘC: Tất cả các trường được yêu cầu. Thiếu bất kỳ trường nào = từ chối.
    """
    
    request_id: UUID4 = Field(
        ...,
        description="EN: Unique request identifier (UUID v4) / VI: Định danh yêu cầu duy nhất (UUID v4)"
    )
    
    actor_id: UUID4 = Field(
        ...,
        description="EN: User/system actor UUID / VI: UUID của tác nhân người dùng/hệ thống"
    )
    
    actor_role: ActorRole = Field(
        ...,
        description="EN: Role of the actor / VI: Vai trò của tác nhân"
    )
    
    purpose: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="EN: Purpose code (e.g., BUSINESS_LICENSE_PROCESSING) / VI: Mã mục đích (ví dụ: BUSINESS_LICENSE_PROCESSING)"
    )
    
    payload_ref: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="EN: Reference to document bundle / VI: Tham chiếu đến gói tài liệu"
    )
    
    risk_class: RiskClass = Field(
        ...,
        description="EN: Pre-classified risk level (may be re-evaluated) / VI: Mức rủi ro được phân loại trước (có thể được đánh giá lại)"
    )
    
    metadata: Optional[Dict[str, Any]] = Field(
        default_factory=dict,
        description="EN: Optional metadata / VI: Siêu dữ liệu tùy chọn"
    )
    
    @field_validator('purpose')
    @classmethod
    def validate_purpose_format(cls, v: str) -> str:
        """
        EN: Purpose must be uppercase with underscores.
        
        VI: Mục đích phải là chữ hoa với dấu gạch dưới.
        """
        if not v.isupper() or not all(c.isalnum() or c == '_' for c in v):
            raise ValueError("EN: purpose must be uppercase with underscores / VI: mục đích phải là chữ hoa với dấu gạch dưới")
        return v
    
    class Config:
        """EN: Pydantic configuration / VI: Cấu hình Pydantic"""
        frozen = True
        json_schema_extra = {
            "example": {
                "request_id": "123e4567-e89b-12d3-a456-426614174000",
                "actor_id": "987fcdeb-51a2-43d7-9f12-1234567890ab",
                "actor_role": "OFFICER",
                "purpose": "BUSINESS_LICENSE_PROCESSING",
                "payload_ref": "doc_bundle_2026_001",
                "risk_class": "MEDIUM"
            }
        }