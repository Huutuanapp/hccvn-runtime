# ============================================
# File: hccvn-runtime/services/ai-runtime-orchestrator/app/schemas/agent_context.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pydantic, typing, datetime
# Imports (VI): pydantic, typing, datetime
# Functions (EN): none
# Functions (VI): none
# Classes (EN): AgentContext
# Classes (VI): AgentContext
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/ai-runtime-orchestrator/app/schemas/agent_context.py

EN: Pydantic schema for Agent Context.
Passed to every agent as READ-ONLY immutable input.

VI: Lược đồ Pydantic cho Ngữ Cảnh Agent.
Được chuyển đến mọi agent dưới dạng đầu vào bất biến CHỈ ĐỌC.

Status: PRODUCTION READY
Authority: docs/AI_AGENT_INTERFACE_SPEC.md
"""

from pydantic import BaseModel, Field, UUID4
from typing import Dict, Any, Optional
from datetime import datetime


class AgentContext(BaseModel):
    """
    EN: Context provided to every agent during execution.
    
    Agents MUST NOT modify this context. It is READ-ONLY.
    
    VI: Ngữ cảnh được cung cấp cho mọi agent trong quá trình thực thi.
    
    Agent PHẢI KHÔNG sửa đổi ngữ cảnh này. Nó là CHỈ ĐỌC.
    """
    
    trace_id: UUID4 = Field(
        ...,
        description="EN: Root trace ID for observability / VI: ID dấu vết gốc để quan sát"
    )
    
    request_id: UUID4 = Field(
        ...,
        description="EN: Original request ID / VI: ID yêu cầu gốc"
    )
    
    actor_id: UUID4 = Field(
        ...,
        description="EN: Actor making the request / VI: Tác nhân tạo ra yêu cầu"
    )
    
    actor_role: str = Field(
        ...,
        description="EN: Actor role (CITIZEN/OFFICER/REVIEWER) / VI: Vai trò tác nhân (CITIZEN/OFFICER/REVIEWER)"
    )
    
    payload_ref: str = Field(
        ...,
        description="EN: Reference to request payload / VI: Tham chiếu đến tải trọng yêu cầu"
    )
    
    loaded_context: Dict[str, Any] = Field(
        default_factory=dict,
        description="EN: Pre-loaded context (rules/vectors/laws) / VI: Ngữ cảnh được tải trước (quy tắc/vector/luật)"
    )
    
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="EN: Context creation timestamp / VI: Dấu thời gian tạo ngữ cảnh"
    )
    
    policy_version: str = Field(
        ...,
        description="EN: Governance policy version / VI: Phiên bản chính sách quản trị"
    )
    
    # EN: Additional metadata for agents
    # VI: Siêu dữ liệu bổ sung cho agent
    risk_class: Optional[str] = Field(
        default=None,
        description="EN: Current risk classification / VI: Phân loại rủi ro hiện tại"
    )
    
    class Config:
        """EN: Pydantic configuration / VI: Cấu hình Pydantic"""
        frozen = True  # EN: Immutable / VI: Bất biến