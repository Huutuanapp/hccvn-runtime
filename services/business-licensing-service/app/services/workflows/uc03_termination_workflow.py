# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/workflows/uc03_termination_workflow.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): datetime, typing, app.services.workflows.base_orchestrator, app.services.workflows.models, app.services.workflows.state_machine, app.schemas.contracts_uc03_ext, app.core.validators
# Imports (VI): datetime, typing, app.services.workflows.base_orchestrator, app.services.workflows.models, app.services.workflows.state_machine, app.schemas.contracts_uc03_ext, app.core.validators
# Functions (EN): get_uc03_orchestrator
# Functions (VI): get_uc03_orchestrator
# Classes (EN): UC03TerminationWorkflow
# Classes (VI): UC03TerminationWorkflow
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/services/workflows/uc03_termination_workflow.py
Purpose: UC-03 Suspension/Termination workflow orchestrator
EN: Coordinates suspension/termination workflow per Decree 168/2025
VI: Điều phối quy trình tạm ngừng/chấm dứt kinh doanh theo Nghị định 168/2025

PHASE 4.C - UC-03 ORCHESTRATION:
- Implements UC-03 workflow using existing base_orchestrator, state_machine, workflow_store
- No changes to validators or data contracts
- State mapping (logical → state machine):
  ACTIVE → REGISTERED
  PENDING_SUSPENSION → SUSPENDED (pending/active suspension handled as SUSPENDED)
  SUSPENDED → SUSPENDED
  TERMINATED → TERMINATED
  REJECTED → REJECTED
"""

from datetime import datetime, timedelta, timezone
from typing import Any, Dict

from app.services.workflows.base_orchestrator import WorkflowOrchestrator
from app.services.workflows.models import (
    WorkflowResult,
    StepResult,
    WorkflowType,
    WorkflowState,
    UC03WorkflowContext,
)
from app.services.workflows.state_machine import BusinessState
from app.schemas.contracts_uc03_ext import (
    UC03TerminationRequest,
    UC03TerminationResponse,
    SubmissionMethod,
    TerminationReason,
)
from app.core.validators import ElectronicAuthenticationValidator


class UC03TerminationWorkflow(WorkflowOrchestrator):
    """Suspension/Termination workflow orchestrator (UC-03)."""

    async def execute(self, context: UC03WorkflowContext) -> WorkflowResult:
        """Execute UC-03 suspension/termination workflow."""

        step1 = await self.execute_step("VALIDATE_REQUEST", self.validate_request, context)
        if not step1.success:
            return WorkflowResult.failure_result(step1.errors, context.workflow_id, context.registration_id)

        step2 = await self.execute_step(
            "VALIDATE_TERMINATION_REASON", self.validate_termination_reason, context
        )
        if not step2.success:
            return WorkflowResult.failure_result(step2.errors, context.workflow_id, context.registration_id)

        step3 = await self.execute_step(
            "APPLY_STATE_TRANSITION", self.apply_state_transition, context
        )
        if not step3.success:
            return WorkflowResult.failure_result(step3.errors, context.workflow_id, context.registration_id)

        if context.is_electronic_submission:
            step4 = await self.execute_step("VALIDATE_ELECTRONIC_AUTH", self.validate_electronic_auth, context)
            if not step4.success:
                return WorkflowResult.failure_result(step4.errors, context.workflow_id, context.registration_id)

        step5 = await self.execute_step("CREATE_TERMINATION_RECORD", self.create_termination_record, context)
        if not step5.success:
            return WorkflowResult.failure_result(step5.errors, context.workflow_id, context.registration_id)

        workflow_state = self.create_workflow_state(context, WorkflowType.SUSPENSION_TERMINATION)
        step6 = await self.execute_step(
            "PERSIST_WORKFLOW_STATE", self.persist_workflow_state_step, context, workflow_state
        )
        if not step6.success:
            return WorkflowResult.failure_result(step6.errors, context.workflow_id, context.registration_id)

        response = self.build_termination_response(context)
        return WorkflowResult.success_result(response, context.workflow_id, context.registration_id)

    # ------------------------------------------------------------------
    # Workflow steps
    # ------------------------------------------------------------------
    async def validate_request(self, context: UC03WorkflowContext) -> StepResult:
        """STEP 1: Validate request data (Pydantic already handled)."""

        request_data: Dict[str, Any] = context.request_data
        context.dissolution_type = request_data.get("dissolution_type")
        context.termination_reason = request_data.get("termination_reason")
        context.dissolution_date = request_data.get("dissolution_date")

        submission_method = request_data.get("submission_method", SubmissionMethod.PAPER)
        try:
            submission_enum = (
                submission_method
                if isinstance(submission_method, SubmissionMethod)
                else SubmissionMethod(submission_method)
            )
        except Exception:
            submission_enum = SubmissionMethod.PAPER
        context.is_electronic_submission = submission_enum == SubmissionMethod.ELECTRONIC

        return StepResult.success_result(
            {
                "message": "Request validation passed",
                "submission_method": submission_enum.value,
                "termination_reason": context.termination_reason,
            }
        )

    async def validate_termination_reason(self, context: UC03WorkflowContext) -> StepResult:
        """STEP 2: Validate termination reason requirements (VAL-028/029/030 rules)."""

        errors = []
        req = context.request_data
        reason = req.get("termination_reason")

        if reason == TerminationReason.BANKRUPTCY:
            if not req.get("bankruptcy_filing_date"):
                errors.append(
                    {
                        "step": "VALIDATE_TERMINATION_REASON",
                        "error": "VAL-028",
                        "message": "Bankruptcy termination requires bankruptcy_filing_date",
                        "details": {},
                    }
                )

        if reason == TerminationReason.MERGER_CONSOLIDATION:
            if not req.get("successor_entity_id"):
                errors.append(
                    {
                        "step": "VALIDATE_TERMINATION_REASON",
                        "error": "VAL-028",
                        "message": "Merger termination requires successor_entity_id",
                        "details": {},
                    }
                )

        if reason in (TerminationReason.LEGAL_DISSOLUTION, TerminationReason.ADMINISTRATIVE_DISSOLUTION):
            if not req.get("court_decision_number"):
                errors.append(
                    {
                        "step": "VALIDATE_TERMINATION_REASON",
                        "error": "VAL-028",
                        "message": f"{reason.value} requires court_decision_number",
                        "details": {},
                    }
                )

        if errors:
            return StepResult.failure_result(errors)

        return StepResult.success_result({"termination_reason_valid": True})

    async def apply_state_transition(self, context: UC03WorkflowContext) -> StepResult:
        """STEP 3: Apply state transition (REGISTERED → SUSPENDED or TERMINATING)."""

        # ACTIVE is represented by BusinessState.REGISTERED in state_machine
        if not context.registration_id or not str(context.registration_id).startswith("REG-"):
            error = {
                "step": "APPLY_STATE_TRANSITION",
                "error": "REGISTRATION_NOT_FOUND",
                "message": f"Registration ID '{context.registration_id}' not found or invalid format",
                "details": {},
            }
            return StepResult.failure_result([error])

        current_state = BusinessState.REGISTERED
        target_state = BusinessState.SUSPENDED if self.is_suspension_request(context.dissolution_type) else BusinessState.TERMINATING

        transition = self.validate_state_transition(current_state, target_state)
        if not transition.is_valid:
            error = {
                "step": "APPLY_STATE_TRANSITION",
                "error": "INVALID_STATE_TRANSITION",
                "message": transition.error,
                "details": {},
            }
            return StepResult.failure_result([error])

        context.current_state = target_state
        context.is_suspension = target_state == BusinessState.SUSPENDED
        return StepResult.success_result(
            {
                "state_transition_valid": True,
                "from_state": current_state.value,
                "to_state": target_state.value,
            }
        )

    async def validate_electronic_auth(self, context: UC03WorkflowContext) -> StepResult:
        """STEP 4: Validate electronic authorization (VAL-025)."""

        auth_data = context.request_data.get("authentication_data", {})
        validator = ElectronicAuthenticationValidator()
        try:
            result = validator.validate(
                submission_method="ELECTRONIC",
                authentication_method=auth_data.get("authentication_method"),
                authentication_token=auth_data.get("authentication_token"),
                applicant_citizen_id=context.request_data.get("submitted_by", ""),
                applicant_full_name=context.request_data.get("submitted_by_name", ""),
                applicant_date_of_birth=context.request_data.get("submitted_by_dob", ""),
            )
            if not result.get("valid", False):
                error = {
                    "step": "VALIDATE_ELECTRONIC_AUTH",
                    "error": result.get("error_code", "VAL025_VALIDATION_FAILED"),
                    "message": result.get("message", "Electronic authentication validation failed"),
                    "details": {},
                }
                return StepResult.failure_result([error])

            return StepResult.success_result({"electronic_auth_validated": True})
        except Exception as exc:
            error = {
                "step": "VALIDATE_ELECTRONIC_AUTH",
                "error": "VAL025_VALIDATION_FAILED",
                "message": f"Electronic authentication validation failed: {str(exc)}",
                "details": {"exception": str(exc)},
            }
            return StepResult.failure_result([error])

    async def create_termination_record(self, context: UC03WorkflowContext) -> StepResult:
        """STEP 5: Create termination/suspension record and set state."""

        termination_id = self.generate_termination_id()
        context.termination_id = termination_id

        target_state = BusinessState.SUSPENDED if context.is_suspension else BusinessState.TERMINATING
        context.current_state = target_state

        context.response_data = {
            "termination_id": termination_id,
            "registration_id": context.registration_id,
            "termination_reason": context.termination_reason,
            "dissolution_date": context.dissolution_date,
            "state": target_state.value,
            "submitted_at": datetime.now(timezone.utc).isoformat(),
            "processing_deadline": self.calculate_processing_deadline(),
        }

        return StepResult.success_result(context.response_data)

    async def persist_workflow_state_step(
        self, context: UC03WorkflowContext, workflow_state: WorkflowState
    ) -> StepResult:
        """STEP 6: Persist workflow state to in-memory store."""

        return self.persist_workflow_state(workflow_state)

    def build_termination_response(self, context: UC03WorkflowContext) -> UC03TerminationResponse:
        """STEP 7: Build UC03TerminationResponse."""

        request_model = UC03TerminationRequest(**context.request_data)

        # Map logical status for response: suspension → SUSPENDED, termination → TERMINATING
        status = BusinessState.SUSPENDED.value if context.is_suspension else BusinessState.TERMINATING.value
        return UC03TerminationResponse(
            termination_id=context.termination_id,
            request_data=request_model,
            validation_passed=True,
            validation_errors=None,
            warnings=None,
            checklist_items=[],
            timestamp=datetime.now(timezone.utc),
            status=status,
        )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def is_suspension_request(self, dissolution_type: str) -> bool:
        """Determine if request is a suspension based on dissolution_type string."""

        if not dissolution_type:
            return False
        return str(dissolution_type).upper() == "SUSPENSION"

    def generate_termination_id(self) -> str:
        """Generate termination ID (TRM-YYYY-NNNNNN)."""

        year = datetime.now().year
        sequence = self.store.count() + 1
        return f"TRM-{year}-{sequence:06d}"

    def calculate_processing_deadline(self) -> str:
        """Calculate processing deadline (3 calendar days for Phase 4)."""

        deadline = datetime.now(timezone.utc) + timedelta(days=3)
        return deadline.isoformat()


# ----------------------------------------------------------------------
# Dependency Injection
# ----------------------------------------------------------------------

def get_uc03_orchestrator() -> UC03TerminationWorkflow:
    """FastAPI dependency provider for UC-03 orchestrator."""

    return UC03TerminationWorkflow()

