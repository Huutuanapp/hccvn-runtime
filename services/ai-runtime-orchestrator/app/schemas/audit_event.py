# ============================================
# File: hccvn-runtime/services/ai-runtime-orchestrator/app/schemas/audit_event.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pydantic, enum, typing, datetime
# Imports (VI): pydantic, enum, typing, datetime
# Functions (EN): none
# Functions (VI): none
# Classes (EN): ActorType, EventType, AuditEvent
# Classes (VI): ActorType, EventType, AuditEvent
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/ai-runtime-orchestrator/app/schemas/audit_event.py

EN: Pydantic schema for Audit Events.
Immutable audit events for full traceability and compliance.

VI: Lược đồ Pydantic cho Sự Kiện Kiểm Toán.
Các sự kiện kiểm toán bất biến để truy vết và tuân thủ đầy đủ.

Status: PRODUCTION READY
Authority: core/contracts/audit.schema.yaml
"""

from pydantic import BaseModel, Field, UUID4
from enum import Enum
from typing import Optional, Dict, Any
from datetime import datetime


class ActorType(str, Enum):
    """EN: Actor type for audit / VI: Loại tác nhân cho kiểm toán"""
    HUMAN = "HUMAN"
    AI = "AI"
    SYSTEM = "SYSTEM"


class EventType(str, Enum):
    """EN: Audit event type enumeration / VI: Liệt kê loại sự kiện kiểm toán"""
    AGENT_EXECUTED = "AGENT_EXECUTED"
    AGENT_ERROR = "AGENT_ERROR"
    ORCHESTRATION_STARTED = "ORCHESTRATION_STARTED"
    ORCHESTRATION_COMPLETED = "ORCHESTRATION_COMPLETED"
    ORCHESTRATION_FAILED = "ORCHESTRATION_FAILED"
    HUMAN_DECISION = "HUMAN_DECISION"
    GOVERNANCE_VIOLATION = "GOVERNANCE_VIOLATION"
    POLICY_CHECK = "POLICY_CHECK"


class AuditEvent(BaseModel):
    """
    EN: Immutable audit event.
    
    MUST be emitted for every AI execution.
    MUST be append-only (never update or delete).
    
    VI: Sự kiện kiểm toán bất biến.
    
    PHẢI được phát cho mọi thực thi AI.
    PHẢI chỉ nối thêm (không bao giờ cập nhật hoặc xóa).
    """
    
    trace_id: UUID4 = Field(
        ...,
        description="EN: Root trace ID / VI: ID dấu vết gốc"
    )
    
    span_id: UUID4 = Field(
        ...,
        description="EN: Agent execution span / VI: Khoảng thực thi agent"
    )
    
    event_type: EventType = Field(
        ...,
        description="EN: Event type / VI: Loại sự kiện"
    )
    
    actor_type: ActorType = Field(
        ...,
        description="EN: Type of actor / VI: Loại tác nhân"
    )
    
    actor_id: Optional[UUID4] = Field(
        default=None,
        description="EN: Actor UUID (null for SYSTEM) / VI: UUID tác nhân (null cho SYSTEM)"
    )
    
    agent_id: Optional[str] = Field(
        default=None,
        description="EN: Agent identifier / VI: Định danh agent"
    )
    
    agent_version: Optional[str] = Field(
        default=None,
        description="EN: Agent version (semantic) / VI: Phiên bản agent (ngữ nghĩa)"
    )
    
    action: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="EN: Action performed / VI: Hành động được thực hiện"
    )
    
    result: str = Field(
        ...,
        description="EN: SUCCESS or FAILURE / VI: THÀNH CÔNG hoặc THẤT BẠI"
    )
    
    reasoning: Optional[str] = Field(
        default=None,
        max_length=5000,
        description="EN: Explanation/reasoning (for explainability) / VI: Giải thích/lý do (để giải thích)"
    )
    
    input_hash: Optional[str] = Field(
        default=None,
        description="EN: SHA256 hash of input / VI: Hàm SHA256 của đầu vào"
    )
    
    output_hash: Optional[str] = Field(
        default=None,
        description="EN: SHA256 hash of output / VI: Hàm SHA256 của đầu ra"
    )
    
    latency_ms: Optional[int] = Field(
        default=None,
        ge=0,
        description="EN: Execution latency in milliseconds / VI: Độ trễ thực thi tính bằng mili giây"
    )
    
    confidence: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="EN: Confidence score / VI: Điểm tin tưởng"
    )
    
    policy_version: str = Field(
        ...,
        description="EN: Governance policy version / VI: Phiên bản chính sách quản trị"
    )
    
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="EN: Event timestamp (ISO 8601 UTC) / VI: Dấu thời gian sự kiện (ISO 8601 UTC)"
    )
    
    context_snapshot: Dict[str, Any] = Field(
        default_factory=dict,
        description="EN: Immutable context snapshot / VI: Ảnh chụp ngữ cảnh bất biến"
    )
    
    class Config:
        """EN: Pydantic configuration / VI: Cấu hình Pydantic"""
        frozen = True  # EN: Immutable / VI: Bất biến
        json_encoders = {
            datetime: lambda v: v.isoformat() + "Z"
        }