# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/workflows/uc02_amendment_workflow.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, datetime, dataclasses, app.services.workflows.base_orchestrator, app.services.workflows.models, app.services.workflows.state_machine, app.core.validators, app.schemas.contracts_uc02_ext
# Imports (VI): typing, datetime, dataclasses, app.services.workflows.base_orchestrator, app.services.workflows.models, app.services.workflows.state_machine, app.core.validators, app.schemas.contracts_uc02_ext
# Functions (EN): get_uc02_orchestrator
# Functions (VI): get_uc02_orchestrator
# Classes (EN): UC02WorkflowContext, UC02AmendmentWorkflow
# Classes (VI): UC02WorkflowContext, UC02AmendmentWorkflow
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/services/workflows/uc02_amendment_workflow.py
Purpose: UC-02 Business Amendment workflow orchestrator
EN: Orchestrates business amendment workflow per Decree 168/2025
VI: Điều phối quy trình sửa đổi thông tin kinh doanh theo Nghị định 168/2025

PHASE 4.B - UC-02 ORCHESTRATION:
- Implements UC-02 workflow: REGISTERED → AMENDING → REGISTERED/REJECTED
- Coordinates Phase 1 validators (VAL-025, VAL-026, VAL-027) conditionally
- Generates amendment IDs and manages state transitions
- NO breaking changes to Phase 1-3
"""

from typing import Optional
from datetime import datetime
from dataclasses import dataclass, field

from app.services.workflows.base_orchestrator import WorkflowOrchestrator
from app.services.workflows.models import (
    WorkflowContext,
    WorkflowResult,
    StepResult,
    WorkflowType,
    WorkflowState
)
from app.services.workflows.state_machine import BusinessState

# Phase 1: Import validators
from app.core.validators import (
    ElectronicAuthenticationValidator,
    BeneficialOwnerValidator,
    BusinessLineValidator
)

# Phase 2: Import data contracts
from app.schemas.contracts_uc02_ext import (
    UC02AmendmentRequest,
    UC02AmendmentResponse,
    AmendmentType,
    SubmissionMethod
)


@dataclass
class UC02WorkflowContext(WorkflowContext):
    """
    UC-02 Amendment workflow context.
    
    EN: Specific context for business amendment workflow.
    VI: Ngữ cảnh cụ thể cho quy trình sửa đổi kinh doanh.
    """
    
    # UC-02 specific fields
    amendment_type: AmendmentType = AmendmentType.GENERAL_INFO
    change_date: str = ""
    changes: dict = field(default_factory=dict)
    
    # Validation flags
    is_electronic_submission: bool = False
    has_beneficial_owners_update: bool = False
    has_business_lines_update: bool = False
    
    # Generated IDs
    amendment_id: Optional[str] = None
    
    def __post_init__(self):
        """Set workflow type for UC-02"""
        self.workflow_type = WorkflowType.AMENDMENT


class UC02AmendmentWorkflow(WorkflowOrchestrator):
    """
    Business Amendment workflow orchestrator (UC-02).
    
    EN: Coordinates 8-step workflow for business amendment per Decree 168/2025.
    VI: Điều phối quy trình 8 bước cho sửa đổi kinh doanh theo Nghị định 168/2025.
    
    Workflow Steps:
        1. VALIDATE_REQUEST: Pydantic model validation
        2. VALIDATE_REGISTRATION_EXISTS: Check registration_id exists
        3. VALIDATE_STATE_TRANSITION: Verify REGISTERED → AMENDING allowed
        4. VALIDATE_ELECTRONIC_AUTH: VAL-025 (conditional: ELECTRONIC only)
        5. VALIDATE_BENEFICIAL_OWNERS: VAL-026 (conditional: if OWNER_CHANGE/OWNERSHIP_RESTRUCTURE)
        6. VALIDATE_BUSINESS_LINES: VAL-027 (conditional: if BUSINESS_LINE_CHANGE)
        7. CREATE_AMENDMENT_RECORD: Generate amendment ID, set state AMENDING
        8. PERSIST_WORKFLOW_STATE: Save to store
        9. RETURN_RESPONSE: Build UC02AmendmentResponse
    
    State Transition: REGISTERED → AMENDING → REGISTERED (approved) / REJECTED (denied)
    
    Example:
        workflow = UC02AmendmentWorkflow()
        context = UC02WorkflowContext(
            workflow_id=str(uuid.uuid4()),
            workflow_type=WorkflowType.AMENDMENT,
            registration_id="REG-2025-001234",
            amendment_type=AmendmentType.OWNER_CHANGE,
            ...
        )
        result = await workflow.execute(context)
    """
    
    async def execute(self, context: UC02WorkflowContext) -> WorkflowResult:
        """
        Execute UC-02 amendment workflow.
        
        Args:
            context: UC02WorkflowContext with request data
        
        Returns:
            WorkflowResult with UC02AmendmentResponse or errors
        
        Coordinates all 9 steps, validates state transition, persists state.
        """
        
        # STEP 1: Validate request (Pydantic handled by FastAPI)
        step1 = await self.execute_step(
            "VALIDATE_REQUEST",
            self.validate_request,
            context
        )
        if not step1.success:
            return WorkflowResult.failure_result(
                step1.errors,
                context.workflow_id
            )
        
        # STEP 2: Validate registration exists
        step2 = await self.execute_step(
            "VALIDATE_REGISTRATION_EXISTS",
            self.validate_registration_exists,
            context
        )
        if not step2.success:
            return WorkflowResult.failure_result(
                step2.errors,
                context.workflow_id,
                context.registration_id
            )
        
        # STEP 3: Validate state transition (REGISTERED → AMENDING)
        step3 = await self.execute_step(
            "VALIDATE_STATE_TRANSITION",
            self.validate_state_transition_step,
            context
        )
        if not step3.success:
            return WorkflowResult.failure_result(
                step3.errors,
                context.workflow_id,
                context.registration_id
            )
        
        # STEP 4: Validate electronic authorization (conditional)
        if context.is_electronic_submission:
            step4 = await self.execute_step(
                "VALIDATE_ELECTRONIC_AUTH",
                self.validate_electronic_auth,
                context
            )
            if not step4.success:
                return WorkflowResult.failure_result(
                    step4.errors,
                    context.workflow_id,
                    context.registration_id
                )
        
        # STEP 5: Validate beneficial owners (conditional)
        if context.has_beneficial_owners_update:
            step5 = await self.execute_step(
                "VALIDATE_BENEFICIAL_OWNERS",
                self.validate_beneficial_owners,
                context
            )
            if not step5.success:
                return WorkflowResult.failure_result(
                    step5.errors,
                    context.workflow_id,
                    context.registration_id
                )
        
        # STEP 6: Validate business lines (conditional)
        if context.has_business_lines_update:
            step6 = await self.execute_step(
                "VALIDATE_BUSINESS_LINES",
                self.validate_business_lines,
                context
            )
            if not step6.success:
                return WorkflowResult.failure_result(
                    step6.errors,
                    context.workflow_id,
                    context.registration_id
                )
        
        # STEP 7: Create amendment record
        step7 = await self.execute_step(
            "CREATE_AMENDMENT_RECORD",
            self.create_amendment_record,
            context
        )
        if not step7.success:
            return WorkflowResult.failure_result(
                step7.errors,
                context.workflow_id,
                context.registration_id
            )
        
        # STEP 8: Persist workflow state
        workflow_state = self.create_workflow_state(
            context,
            WorkflowType.AMENDMENT
        )
        step8 = await self.execute_step(
            "PERSIST_WORKFLOW_STATE",
            self.persist_workflow_state_step,
            context,
            workflow_state
        )
        if not step8.success:
            return WorkflowResult.failure_result(
                step8.errors,
                context.workflow_id,
                context.registration_id
            )
        
        # STEP 9: Build response
        response = self.build_amendment_response(context)
        
        return WorkflowResult.success_result(
            response,
            context.workflow_id,
            context.registration_id
        )
    
    # ========================================================================
    # WORKFLOW STEPS
    # ========================================================================
    
    async def validate_request(self, context: UC02WorkflowContext) -> StepResult:
        """
        STEP 1: Validate request data.
        
        EN: Basic validation of request structure (Pydantic already handled).
        VI: Xác thực cơ bản cấu trúc yêu cầu (Pydantic đã xử lý).
        
        Args:
            context: UC02WorkflowContext with request data
        
        Returns:
            StepResult indicating success (Pydantic validation passed)
        """
        # Pydantic validation already happened in FastAPI
        # This step confirms context is ready for workflow
        return StepResult.success_result({
            "message": "Request validation passed",
            "registration_id": context.registration_id,
            "amendment_type": context.amendment_type.value
        })
    
    async def validate_registration_exists(self, context: UC02WorkflowContext) -> StepResult:
        """
        STEP 2: Validate registration ID exists.
        
        EN: Check if registration_id exists and is in valid state for amendment.
        VI: Kiểm tra registration_id tồn tại và ở trạng thái hợp lệ để sửa đổi.
        
        Phase 4: Simple existence check (in-memory)
        Phase 5: Database lookup with status verification
        
        Args:
            context: UC02WorkflowContext
        
        Returns:
            StepResult with validation result
        """
        # Phase 4: Check if registration_id has valid format
        if not context.registration_id or not context.registration_id.startswith("REG-"):
            error = {
                "step": "VALIDATE_REGISTRATION_EXISTS",
                "error": "REGISTRATION_NOT_FOUND",
                "message": f"Registration ID '{context.registration_id}' not found or invalid format",
                "details": {}
            }
            return StepResult.failure_result([error])
        
        # Phase 5: Will query database for registration record
        # For Phase 4: Assume registration exists if format is valid
        return StepResult.success_result({
            "registration_exists": True,
            "registration_id": context.registration_id
        })
    
    async def validate_state_transition_step(self, context: UC02WorkflowContext) -> StepResult:
        """
        STEP 3: Validate state transition (REGISTERED → AMENDING).
        
        EN: Verify business is in REGISTERED state and can transition to AMENDING.
        VI: Xác minh doanh nghiệp ở trạng thái REGISTERED và có thể chuyển sang AMENDING.
        
        Args:
            context: UC02WorkflowContext
        
        Returns:
            StepResult with validation result
        """
        # Validate state transition using state machine
        # Phase 4: Assume current state is REGISTERED
        # Phase 5: Will query database for actual current state
        current_state = BusinessState.REGISTERED
        target_state = BusinessState.AMENDING
        
        transition = self.validate_state_transition(current_state, target_state)
        
        if not transition.is_valid:
            error = {
                "step": "VALIDATE_STATE_TRANSITION",
                "error": "INVALID_STATE_TRANSITION",
                "message": transition.error,
                "details": {}
            }
            return StepResult.failure_result([error])
        
        # Update context state
        context.current_state = target_state
        
        return StepResult.success_result({
            "state_transition_valid": True,
            "from_state": current_state.value,
            "to_state": target_state.value
        })
    
    async def validate_electronic_auth(self, context: UC02WorkflowContext) -> StepResult:
        """
        STEP 4: Validate electronic authorization (VAL-025).
        
        EN: Validates electronic signature and authorization for ELECTRONIC submissions.
        VI: Xác thực chữ ký điện tử và ủy quyền cho nộp hồ sơ ĐIỆN TỬ.
        
        Conditional: Only runs if submission_method == ELECTRONIC
        
        Args:
            context: UC02WorkflowContext
        
        Returns:
            StepResult with validation results from VAL-025
        """
        if not context.is_electronic_submission:
            return StepResult.skipped_result()
        
        # Get authentication data from context
        auth_data = context.request_data.get("authentication_data", {})
        
        # Call Phase 1 validator (VAL-025)
        validator = ElectronicAuthenticationValidator()
        try:
            result = validator.validate(
                submission_method="ELECTRONIC",
                authentication_method=auth_data.get("authentication_method"),
                authentication_token=auth_data.get("authentication_token"),
                applicant_citizen_id=context.request_data.get("submitted_by", ""),
                applicant_full_name=context.request_data.get("submitted_by_name", ""),
                applicant_date_of_birth=context.request_data.get("submitted_by_dob", "")
            )
            
            if not result.get("valid", False):
                error = {
                    "step": "VALIDATE_ELECTRONIC_AUTH",
                    "error": result.get("error_code", "VAL025_VALIDATION_FAILED"),
                    "message": result.get("message", "Electronic authentication validation failed"),
                    "details": {}
                }
                return StepResult.failure_result([error])
            
            return StepResult.success_result({
                "electronic_auth_validated": True
            })
        except Exception as e:
            error = {
                "step": "VALIDATE_ELECTRONIC_AUTH",
                "error": "VAL025_VALIDATION_FAILED",
                "message": f"Electronic authentication validation failed: {str(e)}",
                "details": {"exception": str(e)}
            }
            return StepResult.failure_result([error])
    
    async def validate_beneficial_owners(self, context: UC02WorkflowContext) -> StepResult:
        """
        STEP 5: Validate beneficial owners (VAL-026).
        
        EN: Validates beneficial ownership structure per Decree 168/2025 Article 19.
        VI: Xác thực cấu trúc sở hữu hưởng lợi theo Điều 19 Nghị định 168/2025.
        
        Conditional: Only runs if amendment involves beneficial owner changes
        
        Business Rules (VAL-026):
        - Maximum 20 beneficial owners
        - Each owns 25-100% directly/indirectly
        - No duplicate CCCDs/Passports
        
        Args:
            context: UC02WorkflowContext
        
        Returns:
            StepResult with validation results from VAL-026
        """
        if not context.has_beneficial_owners_update:
            return StepResult.skipped_result()
        
        # Get beneficial owners from context request data
        beneficial_owners = context.request_data.get("beneficial_owners_updated", [])
        
        # Call Phase 1 validator (VAL-026)
        validator = BeneficialOwnerValidator()
        try:
            result = validator.validate(
                beneficial_owners=beneficial_owners,
                ownership_trigger=True  # Already determined in context
            )
            
            if not result.get("valid", False):
                error = {
                    "step": "VALIDATE_BENEFICIAL_OWNERS",
                    "error": result.get("error_code", "VAL026_VALIDATION_FAILED"),
                    "message": result.get("message", "Beneficial owner validation failed"),
                    "details": {}
                }
                return StepResult.failure_result([error])
            
            return StepResult.success_result({
                "beneficial_owners_validated": True,
                "count": len(beneficial_owners)
            })
        except Exception as e:
            error = {
                "step": "VALIDATE_BENEFICIAL_OWNERS",
                "error": "VAL026_VALIDATION_FAILED",
                "message": f"Beneficial owner validation failed: {str(e)}",
                "details": {"exception": str(e)}
            }
            return StepResult.failure_result([error])
    
    async def validate_business_lines(self, context: UC02WorkflowContext) -> StepResult:
        """
        STEP 6: Validate business line classifications (VAL-027).
        
        EN: Validates business line 4-digit codes per Decree 168/2025 Article 17.
        VI: Xác thực mã ngành nghề 4 chữ số theo Điều 17 Nghị định 168/2025.
        
        Conditional: Only runs if amendment_type == BUSINESS_LINE_CHANGE
        
        Business Rules (VAL-027):
        - 4-digit code format (NNNN)
        - Valid VSIC 2018 code
        - Conditional/prohibited licensing checked
        
        Args:
            context: UC02WorkflowContext
        
        Returns:
            StepResult with validation results from VAL-027
        """
        if not context.has_business_lines_update:
            return StepResult.skipped_result()
        
        # Get business lines from context request data
        business_lines = context.request_data.get("business_lines", [])
        
        # Call Phase 1 validator (VAL-027)
        validator = BusinessLineValidator()
        try:
            result = validator.validate(business_lines=business_lines)
            
            if not result.get("valid", False):
                error = {
                    "step": "VALIDATE_BUSINESS_LINES",
                    "error": result.get("error_code", "VAL027_VALIDATION_FAILED"),
                    "message": result.get("message", "Business line validation failed"),
                    "details": {}
                }
                return StepResult.failure_result([error])
            
            return StepResult.success_result({
                "business_lines_validated": True,
                "count": len(business_lines),
                "has_level_3_legacy": result.get("has_level_3_legacy", False)
            })
        except Exception as e:
            error = {
                "step": "VALIDATE_BUSINESS_LINES",
                "error": "VAL027_VALIDATION_FAILED",
                "message": f"Business line validation failed: {str(e)}",
                "details": {"exception": str(e)}
            }
            return StepResult.failure_result([error])
    
    async def create_amendment_record(self, context: UC02WorkflowContext) -> StepResult:
        """
        STEP 7: Create amendment record with generated IDs.
        
        EN: Generates amendment ID, sets state AMENDING, records submission.
        VI: Tạo mã sửa đổi, đặt trạng thái AMENDING, ghi nhận nộp hồ sơ.
        
        Business Logic:
        - Generate AMD-YYYY-NNNNNN format ID
        - Set state: REGISTERED → AMENDING (or maintain AMENDING if already in progress)
        - Record submission timestamp
        - Store amendment details
        
        Args:
            context: UC02WorkflowContext
        
        Returns:
            StepResult with generated IDs
        """
        # Generate amendment ID
        amendment_id = self.generate_amendment_id()
        
        # Update context
        context.amendment_id = amendment_id
        context.current_state = BusinessState.AMENDING
        
        # Store in response data
        context.response_data = {
            "amendment_id": amendment_id,
            "registration_id": context.registration_id,
            "amendment_type": context.amendment_type.value,
            "state": BusinessState.AMENDING.value,
            "submitted_at": datetime.now().isoformat(),
            "review_deadline": self.calculate_review_deadline(),
            "changes": context.changes
        }
        
        return StepResult.success_result(context.response_data)
    
    async def persist_workflow_state_step(
        self,
        context: UC02WorkflowContext,
        workflow_state: WorkflowState
    ) -> StepResult:
        """
        STEP 8: Persist workflow state to storage.
        
        EN: Saves workflow execution state to in-memory store (Phase 4).
        VI: Lưu trạng thái thực thi quy trình vào lưu trữ trong bộ nhớ (Giai đoạn 4).
        
        Args:
            context: UC02WorkflowContext
            workflow_state: WorkflowState to persist
        
        Returns:
            StepResult indicating persistence success
        """
        return self.persist_workflow_state(workflow_state)
    
    def build_amendment_response(
        self,
        context: UC02WorkflowContext
    ) -> UC02AmendmentResponse:
        """
        STEP 9: Build UC02AmendmentResponse.
        
        EN: Constructs response object with amendment ID and state.
        VI: Xây dựng đối tượng phản hồi với ID sửa đổi và trạng thái.
        
        Args:
            context: UC02WorkflowContext with response data
        
        Returns:
            UC02AmendmentResponse (Pydantic model)
        """
        # Build request object for response
        request_data = UC02AmendmentRequest(
            registration_id=context.registration_id,
            amendment_type=context.amendment_type,
            change_date=context.change_date,
            changes=context.changes,
            submitted_by=context.request_data.get("submitted_by", ""),
            submission_method=SubmissionMethod.ELECTRONIC if context.is_electronic_submission else SubmissionMethod.PAPER
        )
        
        return UC02AmendmentResponse(
            amendment_id=context.amendment_id,
            request_data=request_data,
            validation_passed=True,
            validation_errors=None,
            warnings=None,
            timestamp=datetime.now(),
            status="AMENDING"
        )
    
    # ========================================================================
    # HELPER METHODS
    # ========================================================================
    
    def generate_amendment_id(self) -> str:
        """
        Generate amendment ID.
        
        Returns:
            Amendment ID (format: AMD-YYYY-NNNNNN)
        
        Phase 4: Simple sequential ID
        Phase 5: Database sequence for production IDs
        """
        year = datetime.now().year
        sequence = self.store.count() + 1
        return f"AMD-{year}-{sequence:06d}"
    
    def calculate_review_deadline(self) -> str:
        """
        Calculate DPI review deadline (3 business days).
        
        Returns:
            ISO 8601 datetime string
        
        Phase 4: Simple +3 days
        Phase 5: Business day calculation excluding holidays
        """
        from datetime import timedelta
        deadline = datetime.now() + timedelta(days=3)
        return deadline.isoformat()


# ========================================================================
# DEPENDENCY INJECTION
# ========================================================================

def get_uc02_orchestrator() -> UC02AmendmentWorkflow:
    """
    FastAPI dependency for UC02 workflow orchestrator.
    
    Usage in router:
        @router.post("/submit")
        async def submit_amendment(
            request: UC02AmendmentRequest,
            orchestrator: UC02AmendmentWorkflow = Depends(get_uc02_orchestrator)
        ):
            # ... create context ...
            result = await orchestrator.execute(context)
            return result.response
    """
    return UC02AmendmentWorkflow()

