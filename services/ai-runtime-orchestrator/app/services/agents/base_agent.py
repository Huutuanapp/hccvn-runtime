# ============================================
# File: hccvn-runtime/services/ai-runtime-orchestrator/app/agents/base_agent.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): abc, typing, pydantic, app.schemas.agent_context, app.schemas.audit_event, datetime, hashlib, json, uuid, app.core.logging
# Imports (VI): abc, typing, pydantic, app.schemas.agent_context, app.schemas.audit_event, datetime, hashlib, json, uuid, app.core.logging
# Functions (EN): none
# Functions (VI): none
# Classes (EN): AgentResult, BaseAgent
# Classes (VI): AgentResult, BaseAgent
# Variables (EN): logger
# Variables (VI): logger
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/ai-runtime-orchestrator/app/agents/base_agent.py

EN: Base agent contract for all AI agents in HCCVN-AI.
All agents MUST inherit from this class.

VI: Hợp đồng agent cơ sở cho tất cả các agent AI trong HCCVN-AI.
Tất cả agent PHẢI kế thừa từ lớp này.

Status: PRODUCTION READY
Authority: docs/AI_AGENT_INTERFACE_SPEC.md
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field
from app.schemas.agent_context import AgentContext
from app.schemas.audit_event import AuditEvent, ActorType, EventType
from datetime import datetime
import hashlib
import json
import uuid
from app.core.logging import get_logger

logger = get_logger(__name__)


class AgentResult(BaseModel):
    """
    EN: Standardized result from agent execution.
    
    VI: Kết quả được chuẩn hóa từ thực thi agent.
    """
    
    success: bool = Field(
        ...,
        description="EN: Whether execution was successful / VI: Liệu thực thi có thành công hay không"
    )
    
    data: Dict[str, Any] = Field(
        default_factory=dict,
        description="EN: Result data / VI: Dữ liệu kết quả"
    )
    
    reasoning: str = Field(
        ...,
        description="EN: Explanation of result (for explainability) / VI: Giải thích kết quả (để giải thích)"
    )
    
    confidence: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="EN: Confidence in this result / VI: Tin tưởng vào kết quả này"
    )
    
    errors: list[str] = Field(
        default_factory=list,
        description="EN: Errors if any / VI: Các lỗi nếu có"
    )


class BaseAgent(ABC):
    """
    EN: Abstract base class for all AI agents.
    
    ENFORCES:
    - Pure function (no side effects)
    - No direct DB access
    - No agent-to-agent calls
    - Mandatory explainability
    - Immutable inputs
    
    VI: Lớp cơ sở trừu tượng cho tất cả các agent AI.
    
    THỰC TỊ:
    - Hàm thuần túy (không có tác dụng phụ)
    - Không truy cập DB trực tiếp
    - Không gọi agent khác
    - Giải thích bắt buộc
    - Đầu vào bất biến
    """
    
    def __init__(
        self,
        agent_id: str,
        agent_version: str,
        max_latency_ms: int
    ):
        """
        EN: Initialize base agent.
        
        VI: Khởi tạo agent cơ sở.
        """
        self.agent_id = agent_id
        self.agent_version = agent_version
        self.max_latency_ms = max_latency_ms
        self.logger = get_logger(f"agent.{agent_id}")
    
    @abstractmethod
    async def execute(self, context: AgentContext) -> AgentResult:
        """
        EN: Execute agent logic.
        
        MUST BE OVERRIDDEN by subclasses.
        
        Args:
            context: Immutable AgentContext (READ-ONLY)
        
        Returns:
            AgentResult with success, data, reasoning, confidence
        
        FORBIDDEN:
        - Modifying context
        - Writing to database
        - Calling other agents
        - Side effects
        
        VI: Thực thi logic agent.
        
        PHẢI BỊ GHI ĐÈ bởi các lớp con.
        
        Tham số:
            context: Ngữ cảnh Agent bất biến (CHỈ ĐỌC)
        
        Trả về:
            AgentResult với success, data, reasoning, confidence
        
        BỊ CẤM:
        - Sửa đổi context
        - Ghi vào cơ sở dữ liệu
        - Gọi agent khác
        - Tác dụng phụ
        """
        pass
    
    async def run_with_audit(self, context: AgentContext) -> tuple[AgentResult, AuditEvent]:
        """
        EN: Execute agent and generate audit event.
        
        This method is called by the orchestrator, NOT by the agent itself.
        It wraps agent execution with tracing, timing, and audit logging.
        
        VI: Thực thi agent và tạo sự kiện kiểm toán.
        
        Phương pháp này được gọi bởi bộ điều phối, KHÔNG phải của agent tự nó.
        Nó bao bọc thực thi agent với tracing, timing và ghi nhật ký kiểm toán.
        
        Returns:
            Tuple of (AgentResult, AuditEvent)
        """
        start_time = datetime.utcnow()
        span_id = uuid.uuid4()
        
        self.logger.info(
            "agent_execution_started",
            span_id=str(span_id),
            trace_id=str(context.trace_id),
            request_id=str(context.request_id)
        )
        
        # EN: Compute input hash for immutability verification
        # VI: Tính hàm đầu vào để xác minh bất biến
        input_hash = self._compute_hash(context.model_dump())
        
        try:
            # EN: Execute agent logic
            # VI: Thực thi logic agent
            result = await self.execute(context)
            
            # EN: Compute output hash
            # VI: Tính hàm đầu ra
            output_hash = self._compute_hash(result.model_dump())
            
            # EN: Compute latency
            # VI: Tính độ trễ
            latency_ms = int((datetime.utcnow() - start_time).total_seconds() * 1000)
            
            # EN: Check latency SLA
            # VI: Kiểm tra SLA độ trễ
            if latency_ms > self.max_latency_ms:
                self.logger.warning(
                    "agent_latency_exceeded",
                    span_id=str(span_id),
                    latency_ms=latency_ms,
                    max_latency_ms=self.max_latency_ms
                )
            
            # EN: Create audit event
            # VI: Tạo sự kiện kiểm toán
            audit_event = AuditEvent(
                trace_id=context.trace_id,
                span_id=span_id,
                event_type=EventType.AGENT_EXECUTED if result.success else EventType.AGENT_ERROR,
                actor_type=ActorType.AI,
                actor_id=None,  # EN: AI actor has no user ID / VI: Tác nhân AI không có ID người dùng
                agent_id=self.agent_id,
                agent_version=self.agent_version,
                action=f"EXECUTE_{self.agent_id.upper()}",
                result="SUCCESS" if result.success else "FAILURE",
                reasoning=result.reasoning,
                input_hash=input_hash,
                output_hash=output_hash,
                latency_ms=latency_ms,
                confidence=result.confidence,
                policy_version=context.policy_version,
                timestamp=datetime.utcnow(),
                context_snapshot={
                    "request_id": str(context.request_id),
                    "actor_id": str(context.actor_id),
                    "payload_ref": context.payload_ref
                }
            )
            
            self.logger.info(
                "agent_execution_completed",
                span_id=str(span_id),
                success=result.success,
                confidence=result.confidence,
                latency_ms=latency_ms
            )
            
            return result, audit_event
        
        except Exception as e:
            # EN: Handle agent execution error
            # VI: Xử lý lỗi thực thi agent
            self.logger.error(
                "agent_execution_failed",
                span_id=str(span_id),
                error=str(e),
                error_type=type(e).__name__
            )
            
            # EN: Error audit event
            # VI: Sự kiện kiểm toán lỗi
            audit_event = AuditEvent(
                trace_id=context.trace_id,
                span_id=span_id,
                event_type=EventType.AGENT_ERROR,
                actor_type=ActorType.AI,
                actor_id=None,
                agent_id=self.agent_id,
                agent_version=self.agent_version,
                action=f"EXECUTE_{self.agent_id.upper()}",
                result="FAILURE",
                reasoning=f"EN: Agent execution failed: {str(e)} / VI: Thực thi agent thất bại: {str(e)}",
                input_hash=input_hash,
                output_hash=None,
                latency_ms=int((datetime.utcnow() - start_time).total_seconds() * 1000),
                confidence=0.0,
                policy_version=context.policy_version,
                timestamp=datetime.utcnow(),
                context_snapshot={}
            )
            
            # EN: Return failure result
            # VI: Trả về kết quả thất bại
            result = AgentResult(
                success=False,
                data={},
                reasoning=f"Agent error: {str(e)}",
                confidence=0.0,
                errors=[str(e)]
            )
            
            return result, audit_event
    
    @staticmethod
    def _compute_hash(data: dict) -> str:
        """
        EN: Compute SHA256 hash of data for immutability verification.
        
        VI: Tính hàm SHA256 của dữ liệu để xác minh bất biến.
        """
        json_str = json.dumps(data, sort_keys=True, default=str)
        return hashlib.sha256(json_str.encode()).hexdigest()