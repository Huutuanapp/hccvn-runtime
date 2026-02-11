# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/workflows/models.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): dataclasses, datetime, typing, enum, app.services.workflows.state_machine
# Imports (VI): dataclasses, datetime, typing, enum, app.services.workflows.state_machine
# Functions (EN): none
# Functions (VI): none
# Classes (EN): WorkflowType, WorkflowState, StepResult, WorkflowResult, WorkflowContext, UC01WorkflowContext, UC03WorkflowContext
# Classes (VI): WorkflowType, WorkflowState, StepResult, WorkflowResult, WorkflowContext, UC01WorkflowContext, UC03WorkflowContext
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/services/workflows/models.py
Purpose: Data models for workflow orchestration and state management
EN: Workflow state tracking and execution result models
VI: Mô hình theo dõi trạng thái quy trình làm việc và kết quả thực thi

PHASE 4 - ORCHESTRATION:
- WorkflowState: Persistence model for workflow execution
- StepResult: Result of individual workflow step
- WorkflowResult: Result of complete workflow execution
- WorkflowContext: Execution context for workflow steps
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Dict, Any, Optional
from enum import Enum

from app.services.workflows.state_machine import BusinessState


class WorkflowType(str, Enum):
    """Types of workflows supported"""
    REGISTRATION = "REGISTRATION"  # UC-01
    AMENDMENT = "AMENDMENT"  # UC-02
    SUSPENSION_TERMINATION = "SUSPENSION_TERMINATION"  # UC-03
    AUTHORIZATION = "AUTHORIZATION"  # UC-04


@dataclass
class WorkflowState:
    """
    Persistence model for workflow execution state.
    
    EN: Tracks workflow progress, validation errors, and execution history.
    VI: Theo dõi tiến trình quy trình, lỗi xác thực và lịch sử thực thi.
    
    Phase 4: In-memory dict storage
    Phase 5: Database persistence with timestamps
    """
    
    # Identifiers
    workflow_id: str  # Unique workflow execution ID (UUID)
    registration_id: Optional[str] = None  # Business registration ID (e.g., "REG-2025-001234")
    workflow_type: WorkflowType = WorkflowType.REGISTRATION
    
    # State tracking
    current_state: BusinessState = BusinessState.NOT_REGISTERED
    completed_steps: List[str] = field(default_factory=list)  # Step names completed successfully
    failed_steps: List[str] = field(default_factory=list)  # Step names that failed
    
    # Validation tracking
    validation_errors: List[Dict[str, Any]] = field(default_factory=list)  # All validation errors
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    
    # Workflow data (context-specific)
    data: Dict[str, Any] = field(default_factory=dict)
    
    def add_completed_step(self, step_name: str) -> None:
        """Mark step as completed"""
        if step_name not in self.completed_steps:
            self.completed_steps.append(step_name)
        self.updated_at = datetime.now()
    
    def add_failed_step(self, step_name: str) -> None:
        """Mark step as failed"""
        if step_name not in self.failed_steps:
            self.failed_steps.append(step_name)
        self.updated_at = datetime.now()
    
    def add_validation_error(self, error: Dict[str, Any]) -> None:
        """Add validation error to tracking"""
        self.validation_errors.append(error)
        self.updated_at = datetime.now()
    
    def mark_completed(self) -> None:
        """Mark workflow as completed"""
        self.completed_at = datetime.now()
        self.updated_at = self.completed_at
    
    def is_completed(self) -> bool:
        """Check if workflow completed"""
        return self.completed_at is not None


@dataclass
class StepResult:
    """
    Result of individual workflow step execution.
    
    EN: Captures success/failure, errors, and data from step execution.
    VI: Ghi nhận thành công/thất bại, lỗi và dữ liệu từ thực thi bước.
    """
    
    success: bool  # True if step succeeded
    errors: List[Dict[str, Any]] = field(default_factory=list)  # Validation/execution errors
    data: Dict[str, Any] = field(default_factory=dict)  # Step output data
    skipped: bool = False  # True if step was skipped (conditional logic)
    
    @classmethod
    def success_result(cls, data: Optional[Dict[str, Any]] = None) -> "StepResult":
        """Create successful step result"""
        return cls(success=True, data=data or {})
    
    @classmethod
    def failure_result(cls, errors: List[Dict[str, Any]]) -> "StepResult":
        """Create failed step result"""
        return cls(success=False, errors=errors)
    
    @classmethod
    def skipped_result(cls) -> "StepResult":
        """Create skipped step result"""
        return cls(success=True, skipped=True)


@dataclass
class WorkflowResult:
    """
    Result of complete workflow execution.
    
    EN: Final outcome of workflow with response data or errors.
    VI: Kết quả cuối cùng của quy trình với dữ liệu phản hồi hoặc lỗi.
    """
    
    success: bool  # True if workflow completed successfully
    response: Optional[Any] = None  # Response object (Pydantic model)
    errors: List[Dict[str, Any]] = field(default_factory=list)  # All errors encountered
    workflow_id: str = ""  # Workflow execution ID
    registration_id: Optional[str] = None  # Business registration ID
    
    @classmethod
    def success_result(
        cls,
        response: Any,
        workflow_id: str,
        registration_id: Optional[str] = None
    ) -> "WorkflowResult":
        """Create successful workflow result"""
        return cls(
            success=True,
            response=response,
            workflow_id=workflow_id,
            registration_id=registration_id
        )
    
    @classmethod
    def failure_result(
        cls,
        errors: List[Dict[str, Any]],
        workflow_id: str,
        registration_id: Optional[str] = None
    ) -> "WorkflowResult":
        """Create failed workflow result"""
        return cls(
            success=False,
            errors=errors,
            workflow_id=workflow_id,
            registration_id=registration_id
        )


@dataclass
class WorkflowContext:
    """
    Base execution context for workflow steps.
    
    EN: Carries data between workflow steps, tracks state and errors.
    VI: Mang dữ liệu giữa các bước quy trình, theo dõi trạng thái và lỗi.
    
    Each UC extends this with specific fields.
    """
    
    # Workflow tracking
    workflow_id: str  # Unique workflow execution ID
    workflow_type: WorkflowType
    
    # State tracking
    current_state: BusinessState = BusinessState.NOT_REGISTERED
    completed_steps: List[str] = field(default_factory=list)
    validation_errors: List[Dict[str, Any]] = field(default_factory=list)
    
    # Request data (populated by subclasses)
    request_data: Dict[str, Any] = field(default_factory=dict)
    
    # Output data
    registration_id: Optional[str] = None
    response_data: Dict[str, Any] = field(default_factory=dict)
    
    def add_completed_step(self, step_name: str) -> None:
        """Mark step as completed"""
        if step_name not in self.completed_steps:
            self.completed_steps.append(step_name)
    
    def add_validation_error(self, error: Dict[str, Any]) -> None:
        """Add validation error"""
        self.validation_errors.append(error)
    
    def has_errors(self) -> bool:
        """Check if context has validation errors"""
        return len(self.validation_errors) > 0


@dataclass
class UC01WorkflowContext(WorkflowContext):
    """
    UC-01 Registration workflow context.
    
    EN: Specific context for business registration workflow.
    VI: Ngữ cảnh cụ thể cho quy trình đăng ký kinh doanh.
    """
    
    # UC-01 specific fields
    business_name: str = ""
    business_name_intl: Optional[str] = None
    registration_address: Optional[Dict[str, Any]] = None
    legal_representative: Optional[Dict[str, Any]] = None
    
    # Validation flags
    is_electronic_submission: bool = False
    has_beneficial_owners: bool = False
    beneficial_owners_count: int = 0
    
    # Generated IDs
    enterprise_code: Optional[str] = None
    tax_code: Optional[str] = None
    
    def __post_init__(self):
        """Set workflow type for UC-01"""
        self.workflow_type = WorkflowType.REGISTRATION


@dataclass
class UC03WorkflowContext(WorkflowContext):
    """
    UC-03 Suspension/Termination workflow context.
    
    Carries request data and execution flags for suspension or termination
    flows. Designed to be backward compatible with existing UC-01/UC-02
    patterns without modifying validators or contracts.
    """

    termination_reason: Optional[str] = None
    dissolution_type: Optional[str] = None
    is_electronic_submission: bool = False
    is_suspension: bool = False
    termination_id: Optional[str] = None
    dissolution_date: Optional[str] = None

    def __post_init__(self):
        """Set workflow type for UC-03"""
        self.workflow_type = WorkflowType.SUSPENSION_TERMINATION

