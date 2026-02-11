# ============================================
# File: hccvn-runtime/services/ai-runtime-orchestrator/app/core/exceptions.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): none
# Imports (VI): none
# Functions (EN): handle_exception_failclosed
# Functions (VI): handle_exception_failclosed
# Classes (EN): OrchestratorException, GovernanceViolation, PolicyCheckFailed, ContextLoadingError, AgentExecutionError, AgentTimeoutError, AuditingError, DecisionBoundaryViolation, InvalidRequestError, RiskClassificationError
# Classes (VI): OrchestratorException, GovernanceViolation, PolicyCheckFailed, ContextLoadingError, AgentExecutionError, AgentTimeoutError, AuditingError, DecisionBoundaryViolation, InvalidRequestError, RiskClassificationError
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/ai-runtime-orchestrator/app/core/exceptions.py

EN: Custom exception classes for AI Runtime Orchestrator.
All exceptions are fail-closed by default.

VI: Các lớp ngoại lệ tùy chỉnh cho Bộ Điều Phối Thời Gian Chạy AI.
Tất cả các ngoại lệ được đóng-thất bại theo mặc định.

Status: PRODUCTION READY
Authority: docs/AI_RUNTIME_ORCHESTRATOR_DESIGN.md Section 11
"""


class OrchestratorException(Exception):
    """
    EN: Base exception for orchestrator errors.
    All orchestrator exceptions inherit from this.
    
    VI: Ngoại lệ cơ sở cho lỗi bộ điều phối.
    Tất cả các ngoại lệ bộ điều phối kế thừa từ ngoại lệ này.
    """
    pass


class GovernanceViolation(OrchestratorException):
    """
    EN: Raised when governance rules are violated.
    Triggers immediate fail-closed behavior.
    
    VI: Được nâng lên khi các quy tắc quản trị bị vi phạm.
    Kích hoạt hành vi đóng-thất bại ngay lập tức.
    """
    pass


class PolicyCheckFailed(GovernanceViolation):
    """
    EN: Raised when policy validation fails.
    
    VI: Được nâng lên khi xác thực chính sách thất bại.
    """
    pass


class ContextLoadingError(OrchestratorException):
    """
    EN: Raised when context loading fails.
    
    VI: Được nâng lên khi tải ngữ cảnh thất bại.
    """
    pass


class AgentExecutionError(OrchestratorException):
    """
    EN: Raised when agent execution fails.
    
    VI: Được nâng lên khi thực thi agent thất bại.
    """
    pass


class AgentTimeoutError(AgentExecutionError):
    """
    EN: Raised when agent execution exceeds timeout.
    Fail-closed: stop orchestration immediately.
    
    VI: Được nâng lên khi thực thi agent vượt quá thời gian chờ.
    Đóng-thất bại: dừng điều phối ngay lập tức.
    """
    pass


class AuditingError(OrchestratorException):
    """
    EN: Raised when audit event emission fails.
    Critical: if audit fails, orchestration must fail.
    
    VI: Được nâng lên khi phát sự kiện kiểm toán thất bại.
    Quan trọng: nếu kiểm toán thất bại, điều phối phải thất bại.
    """
    pass


class DecisionBoundaryViolation(GovernanceViolation):
    """
    EN: Raised when decision boundary checks fail.
    
    VI: Được nâng lên khi kiểm tra ranh giới quyết định thất bại.
    """
    pass


class InvalidRequestError(OrchestratorException):
    """
    EN: Raised when request validation fails.
    
    VI: Được nâng lên khi xác thực yêu cầu thất bại.
    """
    pass


class RiskClassificationError(OrchestratorException):
    """
    EN: Raised when risk classification fails.
    
    VI: Được nâng lên khi phân loại rủi ro thất bại.
    """
    pass


def handle_exception_failclosed(exc: Exception) -> dict:
    """
    EN: Convert any exception to fail-closed response.
    Used when orchestration encounters any error.
    
    VI: Chuyển đổi mọi ngoại lệ thành phản hồi đóng-thất bại.
    Được sử dụng khi điều phối gặp bất kỳ lỗi nào.
    
    Args:
        exc: The exception that occurred
    
    Returns:
        Fail-closed response dictionary
    """
    from datetime import datetime
    from uuid import uuid4
    
    return {
        "decision_status": "REFUSE",
        "next_step": "error_review",
        "explanation_ref": str(uuid4()),
        "confidence": 0.0,
        "error_reason": str(exc),
        "error_type": exc.__class__.__name__,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }