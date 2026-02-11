# ============================================
# File: hccvn-runtime/services/ai-runtime-orchestrator/app/schemas/orchestrator_response.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pydantic, enum, typing, datetime
# Imports (VI): pydantic, enum, typing, datetime
# Functions (EN): none
# Functions (VI): none
# Classes (EN): DecisionStatus, OrchestratorResponse
# Classes (VI): DecisionStatus, OrchestratorResponse
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/ai-runtime-orchestrator/app/schemas/orchestrator_response.py

EN: Pydantic schema for AI Runtime Orchestrator output response.
Enforces strict contract: standardized output format.

VI: Lược đồ Pydantic cho phản hồi đầu ra của Bộ Điều Phối Thời Gian Chạy AI.
Thực thi hợp đồng nghiêm ngặt: định dạng đầu ra được chuẩn hóa.

Status: PRODUCTION READY
Authority: core/contracts/decision.schema.yaml
"""

from pydantic import BaseModel, Field, UUID4
from enum import Enum
from typing import Optional, List
from datetime import datetime


class DecisionStatus(str, Enum):
    """EN: Decision status enumeration / VI: Liệt kê trạng thái quyết định"""
    PROPOSE = "PROPOSE"               # EN: AI proposes action / VI: AI đề xuất hành động
    REQUIRE_HUMAN = "REQUIRE_HUMAN"   # EN: Escalate to human / VI: Tăng lên cho con người
    REFUSE = "REFUSE"                 # EN: AI refuses / VI: AI từ chối


class OrchestratorResponse(BaseModel):
    """
    EN: Output contract for AI Runtime Orchestrator.
    
    This is the ONLY valid output format allowed.
    
    VI: Hợp đồng đầu ra cho Bộ Điều Phối Thời Gian Chạy AI.
    
    Đây là định dạng đầu ra DUY NHẤT hợp lệ được phép.
    """
    
    decision_status: DecisionStatus = Field(
        ...,
        description="EN: Final decision status / VI: Trạng thái quyết định cuối cùng"
    )
    
    next_step: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="EN: Next action (agent_name or 'human_review') / VI: Hành động tiếp theo (tên_agent hoặc 'human_review')"
    )
    
    explanation_ref: str = Field(
        ...,
        min_length=1,
        description="EN: Reference to audit log entry / VI: Tham chiếu đến mục nhật ký kiểm toán"
    )
    
    confidence: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="EN: Confidence score (0.0-1.0) / VI: Điểm tin tưởng (0,0-1,0)"
    )
    
    request_id: UUID4 = Field(
        ...,
        description="EN: Original request ID (for traceability) / VI: ID yêu cầu gốc (để truy vết)"
    )
    
    policy_version: str = Field(
        ...,
        description="EN: Governance policy version (YYYY-MM-DD) / VI: Phiên bản chính sách quản trị (YYYY-MM-DD)"
    )
    
    escalation_reasons: Optional[List[str]] = Field(
        default_factory=list,
        description="EN: Reasons for escalation if REQUIRE_HUMAN / VI: Lý do tăng lên nếu REQUIRE_HUMAN"
    )
    
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="EN: Decision timestamp (ISO 8601 UTC) / VI: Dấu thời gian quyết định (ISO 8601 UTC)"
    )
    
    class Config:
        """EN: Pydantic configuration / VI: Cấu hình Pydantic"""
        frozen = True
        json_encoders = {
            datetime: lambda v: v.isoformat() + "Z"
        }
        json_schema_extra = {
            "example": {
                "decision_status": "PROPOSE",
                "next_step": "human_review",
                "explanation_ref": "audit_log_uuid_987fcdeb-51a2-43d7",
                "confidence": 0.87,
                "request_id": "123e4567-e89b-12d3-a456-426614174000",
                "policy_version": "2026-01-24",
                "escalation_reasons": [],
                "timestamp": "2026-01-24T10:30:45.123456Z"
            }
        }