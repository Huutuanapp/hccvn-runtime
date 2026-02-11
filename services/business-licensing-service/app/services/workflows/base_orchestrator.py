# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/workflows/base_orchestrator.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): abc, typing, uuid, datetime, app.services.workflows.models, app.services.workflows.state_machine, app.services.workflows.workflow_store
# Imports (VI): abc, typing, uuid, datetime, app.services.workflows.models, app.services.workflows.state_machine, app.services.workflows.workflow_store
# Functions (EN): none
# Functions (VI): none
# Classes (EN): WorkflowOrchestrator
# Classes (VI): WorkflowOrchestrator
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/services/workflows/base_orchestrator.py
Purpose: Base workflow orchestrator abstract class
EN: Coordinates workflow step execution, state transitions, and persistence
VI: Điều phối thực thi bước quy trình, chuyển đổi trạng thái và lưu trữ

PHASE 4 - ORCHESTRATION:
- Abstract base class for all workflow orchestrators
- Step execution with error handling
- State transition validation
- Workflow state persistence
"""

from abc import ABC, abstractmethod
from typing import Callable, Any
import uuid
from datetime import datetime

from app.services.workflows.models import (
    WorkflowContext,
    WorkflowResult,
    StepResult,
    WorkflowState,
    WorkflowType
)
from app.services.workflows.state_machine import BusinessState, StateMachine, ValidationResult
from app.services.workflows.workflow_store import workflow_store


class WorkflowOrchestrator(ABC):
    """
    Base abstract class for workflow orchestration.
    
    EN: Coordinates workflow steps, validates state transitions, persists state.
    VI: Điều phối các bước quy trình, xác thực chuyển đổi trạng thái, lưu trạng thái.
    
    Subclasses implement execute() method with UC-specific workflow steps.
    
    Example:
        class UC01RegistrationWorkflow(WorkflowOrchestrator):
            async def execute(self, context: UC01WorkflowContext) -> WorkflowResult:
                # Step 1: Validate request
                step1 = await self.execute_step(
                    "VALIDATE_REQUEST",
                    self.validate_request,
                    context
                )
                if not step1.success:
                    return WorkflowResult.failure_result(step1.errors, context.workflow_id)
                
                # ... more steps ...
                
                return WorkflowResult.success_result(response, context.workflow_id)
    """
    
    def __init__(self):
        """Initialize orchestrator with workflow store"""
        self.store = workflow_store
        self.state_machine = StateMachine
    
    @abstractmethod
    async def execute(self, context: WorkflowContext) -> WorkflowResult:
        """
        Execute workflow steps.
        
        Args:
            context: WorkflowContext with request data
        
        Returns:
            WorkflowResult with response or errors
        
        Subclasses MUST implement this method with UC-specific steps.
        """
        pass
    
    async def execute_step(
        self,
        step_name: str,
        step_func: Callable,
        context: WorkflowContext,
        *args,
        **kwargs
    ) -> StepResult:
        """
        Execute workflow step with error handling.
        
        Args:
            step_name: Name of step (for tracking)
            step_func: Step function to execute
            context: WorkflowContext for step execution
            *args, **kwargs: Arguments to pass to step function
        
        Returns:
            StepResult with success/failure and data
        
        Updates context.completed_steps on success.
        """
        try:
            # Execute step
            result = await step_func(context, *args, **kwargs)
            
            # If step succeeded, track completion
            if result.success and not result.skipped:
                context.add_completed_step(step_name)
            
            return result
            
        except Exception as e:
            # Unexpected error during step execution
            error = {
                "step": step_name,
                "error": "STEP_EXECUTION_ERROR",
                "message": f"Unexpected error in step {step_name}: {str(e)}",
                "details": {"exception": str(e)}
            }
            context.add_validation_error(error)
            return StepResult.failure_result([error])
    
    def validate_state_transition(
        self,
        from_state: BusinessState,
        to_state: BusinessState
    ) -> ValidationResult:
        """
        Validate state transition using state machine.
        
        Args:
            from_state: Current business state
            to_state: Target business state
        
        Returns:
            ValidationResult with is_valid flag and error message
        
        Example:
            >>> result = self.validate_state_transition(
            ...     BusinessState.NOT_REGISTERED,
            ...     BusinessState.PENDING_REVIEW
            ... )
            >>> result.is_valid
            True
        """
        return self.state_machine.validate_transition(from_state, to_state)
    
    def create_workflow_state(
        self,
        context: WorkflowContext,
        workflow_type: WorkflowType
    ) -> WorkflowState:
        """
        Create WorkflowState from context.
        
        Args:
            context: Current workflow context
            workflow_type: Type of workflow (REGISTRATION, AMENDMENT, etc.)
        
        Returns:
            WorkflowState ready for persistence
        """
        return WorkflowState(
            workflow_id=context.workflow_id,
            registration_id=context.registration_id,
            workflow_type=workflow_type,
            current_state=context.current_state,
            completed_steps=context.completed_steps.copy(),
            validation_errors=context.validation_errors.copy(),
            created_at=datetime.now(),
            updated_at=datetime.now(),
            data=context.response_data.copy()
        )
    
    def persist_workflow_state(
        self,
        workflow_state: WorkflowState
    ) -> StepResult:
        """
        Persist workflow state to storage.
        
        Args:
            workflow_state: WorkflowState to save
        
        Returns:
            StepResult indicating success/failure
        
        Phase 4: Saves to in-memory store
        Phase 5: Will save to database
        """
        try:
            self.store.save(workflow_state)
            return StepResult.success_result({
                "workflow_id": workflow_state.workflow_id,
                "persisted_at": datetime.now().isoformat()
            })
        except Exception as e:
            error = {
                "step": "PERSIST_WORKFLOW_STATE",
                "error": "PERSISTENCE_ERROR",
                "message": f"Failed to persist workflow state: {str(e)}",
                "details": {"exception": str(e)}
            }
            return StepResult.failure_result([error])
    
    def generate_workflow_id(self) -> str:
        """
        Generate unique workflow execution ID.
        
        Returns:
            UUID string
        """
        return str(uuid.uuid4())
    
    def generate_registration_id(self, prefix: str = "REG") -> str:
        """
        Generate business registration ID.
        
        Args:
            prefix: ID prefix (default "REG")
        
        Returns:
            Registration ID (format: {PREFIX}-YYYY-NNNNNN)
        
        Example:
            >>> self.generate_registration_id("REG")
            'REG-2025-001234'
        """
        year = datetime.now().year
        # Phase 4: Simple counter-based ID
        # Phase 5: Database sequence for production IDs
        sequence = self.store.count() + 1
        return f"{prefix}-{year}-{sequence:06d}"
    
    def build_error_response(
        self,
        context: WorkflowContext,
        http_status: int = 400
    ) -> dict:
        """
        Build error response from context validation errors.
        
        Args:
            context: WorkflowContext with validation errors
            http_status: HTTP status code
        
        Returns:
            Dict formatted for API error response
        """
        return {
            "status": "error",
            "http_status": http_status,
            "errors": context.validation_errors,
            "workflow_id": context.workflow_id
        }

