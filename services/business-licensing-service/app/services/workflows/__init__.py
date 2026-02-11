# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/workflows/__init__.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): app.services.workflows.state_machine, app.services.workflows.models, app.services.workflows.workflow_store, app.services.workflows.base_orchestrator, app.services.workflows.uc01_registration_workflow, app.services.workflows.uc02_amendment_workflow, app.services.workflows.uc03_termination_workflow
# Imports (VI): app.services.workflows.state_machine, app.services.workflows.models, app.services.workflows.workflow_store, app.services.workflows.base_orchestrator, app.services.workflows.uc01_registration_workflow, app.services.workflows.uc02_amendment_workflow, app.services.workflows.uc03_termination_workflow
# Functions (EN): none
# Functions (VI): none
# Classes (EN): none
# Classes (VI): none
# Variables (EN): __all__
# Variables (VI): __all__
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/services/workflows/__init__.py
Purpose: Workflow orchestration package
EN: Workflow orchestration and state management for business licensing processes
VI: Điều phối quy trình công việc và quản lý trạng thái cho quy trình cấp phép kinh doanh

PHASE 4 - ORCHESTRATION:
- State machine with business lifecycle states
- Workflow orchestration base class
- UC-01 registration workflow implementation
- In-memory workflow state storage
"""

from app.services.workflows.state_machine import BusinessState, StateMachine, ValidationResult
from app.services.workflows.models import (
    WorkflowState,
    StepResult,
    WorkflowResult,
    WorkflowContext,
    UC01WorkflowContext,
    UC03WorkflowContext,
    WorkflowType
)
from app.services.workflows.workflow_store import workflow_store, WorkflowStore
from app.services.workflows.base_orchestrator import WorkflowOrchestrator
from app.services.workflows.uc01_registration_workflow import (
    UC01RegistrationWorkflow,
    get_uc01_orchestrator
)
from app.services.workflows.uc02_amendment_workflow import (
    UC02AmendmentWorkflow,
    UC02WorkflowContext,
    get_uc02_orchestrator
)
from app.services.workflows.uc03_termination_workflow import (
    UC03TerminationWorkflow,
    get_uc03_orchestrator
)

__all__ = [
    # State machine
    "BusinessState",
    "StateMachine",
    "ValidationResult",
    
    # Models
    "WorkflowState",
    "StepResult",
    "WorkflowResult",
    "WorkflowContext",
    "UC01WorkflowContext",
    "UC02WorkflowContext",
    "UC03WorkflowContext",
    "WorkflowType",
    
    # Storage
    "workflow_store",
    "WorkflowStore",
    
    # Orchestrators
    "WorkflowOrchestrator",
    "UC01RegistrationWorkflow",
    "UC02AmendmentWorkflow",
    "get_uc01_orchestrator",
    "get_uc02_orchestrator",
    "UC03TerminationWorkflow",
    "get_uc03_orchestrator",
]

