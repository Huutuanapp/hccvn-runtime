# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/workflows/uc01_registration_workflow.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, datetime, app.services.workflows.base_orchestrator, app.services.workflows.models, app.services.workflows.state_machine, app.core.validators, app.schemas.contracts_uc01_ext
# Imports (VI): typing, datetime, app.services.workflows.base_orchestrator, app.services.workflows.models, app.services.workflows.state_machine, app.core.validators, app.schemas.contracts_uc01_ext
# Functions (EN): get_uc01_orchestrator
# Functions (VI): get_uc01_orchestrator
# Classes (EN): UC01RegistrationWorkflow
# Classes (VI): UC01RegistrationWorkflow
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/services/workflows/uc01_registration_workflow.py
Purpose: UC-01 Business Registration workflow orchestrator
EN: Orchestrates business registration workflow with 7 steps per Decree 168/2025
VI: Điều phối quy trình đăng ký kinh doanh với 7 bước theo Nghị định 168/2025

PHASE 4 - ORCHESTRATION:
- Implements UC-01 workflow: NOT_REGISTERED → PENDING_REVIEW
- Coordinates Phase 1 validators (VAL-025, VAL-026, VAL-027)
- Generates registration IDs and manages state
- NO breaking changes to Phase 1-3
"""

from typing import Optional
from datetime import datetime

from app.services.workflows.base_orchestrator import WorkflowOrchestrator
from app.services.workflows.models import (
    UC01WorkflowContext,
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
from app.schemas.contracts_uc01_ext import (
    UC01RegistrationRequest,
    UC01RegistrationResponse,
    SubmissionMethod
)


class UC01RegistrationWorkflow(WorkflowOrchestrator):
    """
    Business Registration workflow orchestrator (UC-01).
    
    EN: Coordinates 7-step workflow for business registration per Decree 168/2025.
    VI: Điều phối quy trình 7 bước cho đăng ký kinh doanh theo Nghị định 168/2025.
    
    Workflow Steps:
        1. VALIDATE_REQUEST: Pydantic model validation
        2. VALIDATE_ELECTRONIC_AUTH: VAL-025 (conditional: ELECTRONIC only)
        3. VALIDATE_BENEFICIAL_OWNERS: VAL-026 (conditional: if provided)
        4. VALIDATE_BUSINESS_LINES: VAL-027 (always)
        5. CREATE_REGISTRATION_RECORD: Generate IDs, set state
        6. PERSIST_WORKFLOW_STATE: Save to store
        7. RETURN_RESPONSE: Build UC01RegistrationResponse
    
    State Transition: NOT_REGISTERED → PENDING_REVIEW
    
    Example:
        workflow = UC01RegistrationWorkflow()
        context = UC01WorkflowContext(
            workflow_id=str(uuid.uuid4()),
            workflow_type=WorkflowType.REGISTRATION,
            business_name="Tech Startup VN",
            ...
        )
        result = await workflow.execute(context)
    """
    
    async def execute(self, context: UC01WorkflowContext) -> WorkflowResult:
        """
        Execute UC-01 registration workflow.
        
        Args:
            context: UC01WorkflowContext with request data
        
        Returns:
            WorkflowResult with UC01RegistrationResponse or errors
        
        Coordinates all 7 steps, validates state transition, persists state.
        """
        
        # STEP 1: Validate request (Pydantic handled by FastAPI)
        # This step is implicit - Pydantic validation happens before workflow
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
        
        # STEP 2: Validate electronic authorization (conditional)
        if context.is_electronic_submission:
            step2 = await self.execute_step(
                "VALIDATE_ELECTRONIC_AUTH",
                self.validate_electronic_auth,
                context
            )
            if not step2.success:
                return WorkflowResult.failure_result(
                    step2.errors,
                    context.workflow_id
                )
        
        # STEP 3: Validate beneficial owners (conditional)
        if context.has_beneficial_owners:
            step3 = await self.execute_step(
                "VALIDATE_BENEFICIAL_OWNERS",
                self.validate_beneficial_owners,
                context
            )
            if not step3.success:
                return WorkflowResult.failure_result(
                    step3.errors,
                    context.workflow_id
                )
        
        # STEP 4: Validate business lines (always)
        step4 = await self.execute_step(
            "VALIDATE_BUSINESS_LINES",
            self.validate_business_lines,
            context
        )
        if not step4.success:
            return WorkflowResult.failure_result(
                step4.errors,
                context.workflow_id
            )
        
        # STEP 5: Create registration record
        step5 = await self.execute_step(
            "CREATE_REGISTRATION_RECORD",
            self.create_registration_record,
            context
        )
        if not step5.success:
            return WorkflowResult.failure_result(
                step5.errors,
                context.workflow_id
            )
        
        # STEP 6: Persist workflow state
        workflow_state = self.create_workflow_state(
            context,
            WorkflowType.REGISTRATION
        )
        step6 = await self.execute_step(
            "PERSIST_WORKFLOW_STATE",
            self.persist_workflow_state_step,
            context,
            workflow_state
        )
        if not step6.success:
            return WorkflowResult.failure_result(
                step6.errors,
                context.workflow_id
            )
        
        # STEP 7: Build response
        response = self.build_registration_response(context)
        
        return WorkflowResult.success_result(
            response,
            context.workflow_id,
            context.registration_id
        )
    
    # ========================================================================
    # WORKFLOW STEPS
    # ========================================================================
    
    async def validate_request(self, context: UC01WorkflowContext) -> StepResult:
        """
        STEP 1: Validate request data.
        
        EN: Basic validation of request structure (Pydantic already handled).
        VI: Xác thực cơ bản cấu trúc yêu cầu (Pydantic đã xử lý).
        
        Args:
            context: UC01WorkflowContext with request data
        
        Returns:
            StepResult indicating success (Pydantic validation passed)
        """
        # Pydantic validation already happened in FastAPI
        # This step confirms context is ready for workflow
        return StepResult.success_result({
            "message": "Request validation passed",
            "business_name": context.business_name
        })
    
    async def validate_electronic_auth(self, context: UC01WorkflowContext) -> StepResult:
        """
        STEP 2: Validate electronic authorization (VAL-025).
        
        EN: Validates electronic signature and authorization for ELECTRONIC submissions.
        VI: Xác thực chữ ký điện tử và ủy quyền cho nộp hồ sơ ĐIỆN TỬ.
        
        Conditional: Only runs if submission_method == ELECTRONIC
        
        Args:
            context: UC01WorkflowContext
        
        Returns:
            StepResult with validation results from VAL-025
        """
        if not context.is_electronic_submission:
            return StepResult.skipped_result()
        
        # Get authentication data from context
        auth_data = context.request_data.get("authentication", {})
        legal_rep = context.legal_representative or {}
        
        # Call Phase 1 validator (VAL-025)
        validator = ElectronicAuthenticationValidator()
        try:
            validator.validate(
                submission_method="ELECTRONIC",
                authentication_method=auth_data.get("authentication_method"),
                authentication_token=auth_data.get("authentication_token"),
                applicant_citizen_id=legal_rep.get("citizen_id", ""),
                applicant_full_name=legal_rep.get("full_name", "")
            )
            return StepResult.success_result({
                "electronic_auth_validated": True
            })
        except Exception as e:
            # Convert validation errors to workflow errors
            error = {
                "step": "VALIDATE_ELECTRONIC_AUTH",
                "error": "VAL025_VALIDATION_FAILED",
                "message": f"Electronic authentication validation failed: {str(e)}",
                "details": {"exception": str(e)}
            }
            return StepResult.failure_result([error])
    
    async def validate_beneficial_owners(self, context: UC01WorkflowContext) -> StepResult:
        """
        STEP 3: Validate beneficial owners (VAL-026).
        
        EN: Validates beneficial ownership structure per Decree 168/2025 Article 19.
        VI: Xác thực cấu trúc sở hữu hưởng lợi theo Điều 19 Nghị định 168/2025.
        
        Conditional: Only runs if beneficial_owners provided
        
        Business Rules (VAL-026):
        - Maximum 20 beneficial owners
        - Each owns 25-100% directly/indirectly
        - No duplicate CCCDs/Passports
        
        Args:
            context: UC01WorkflowContext
        
        Returns:
            StepResult with validation results from VAL-026
        """
        if not context.has_beneficial_owners:
            return StepResult.skipped_result()
        
        # Get beneficial owners from context request data
        beneficial_owners = context.request_data.get("beneficial_owners", [])
        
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
    
    async def validate_business_lines(self, context: UC01WorkflowContext) -> StepResult:
        """
        STEP 4: Validate business line classifications (VAL-027).
        
        EN: Validates business line 4-digit codes per Decree 168/2025 Article 17.
        VI: Xác thực mã ngành nghề 4 chữ số theo Điều 17 Nghị định 168/2025.
        
        Always runs (required field).
        
        Business Rules (VAL-027):
        - 4-digit code format (NNNN)
        - Valid VSIC 2018 code
        - Conditional/prohibited licensing checked
        
        Args:
            context: UC01WorkflowContext
        
        Returns:
            StepResult with validation results from VAL-027
        """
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
    
    async def create_registration_record(self, context: UC01WorkflowContext) -> StepResult:
        """
        STEP 5: Create registration record with generated IDs.
        
        EN: Generates registration ID, enterprise code, tax code, sets state.
        VI: Tạo mã đăng ký, mã doanh nghiệp, mã số thuế, đặt trạng thái.
        
        Business Logic:
        - Generate REG-YYYY-NNNNNN format ID
        - Generate 13-digit enterprise code
        - Generate 10-digit tax code
        - Set state: NOT_REGISTERED → PENDING_REVIEW
        - Record submission timestamp
        
        Args:
            context: UC01WorkflowContext
        
        Returns:
            StepResult with generated IDs
        """
        # Validate state transition
        transition = self.validate_state_transition(
            BusinessState.NOT_REGISTERED,
            BusinessState.PENDING_REVIEW
        )
        if not transition.is_valid:
            return StepResult.failure_result([{
                "step": "CREATE_REGISTRATION_RECORD",
                "error": "INVALID_STATE_TRANSITION",
                "message": transition.error,
                "details": {}
            }])
        
        # Generate IDs
        registration_id = self.generate_registration_id("REG")
        enterprise_code = self.generate_enterprise_code()
        tax_code = self.generate_tax_code()
        
        # Update context
        context.registration_id = registration_id
        context.enterprise_code = enterprise_code
        context.tax_code = tax_code
        context.current_state = BusinessState.PENDING_REVIEW
        
        # Store in response data
        context.response_data = {
            "registration_id": registration_id,
            "enterprise_code": enterprise_code,
            "tax_code": tax_code,
            "state": BusinessState.PENDING_REVIEW.value,
            "submitted_at": datetime.now().isoformat(),
            "review_deadline": self.calculate_review_deadline()
        }
        
        return StepResult.success_result(context.response_data)
    
    async def persist_workflow_state_step(
        self,
        context: UC01WorkflowContext,
        workflow_state: WorkflowState
    ) -> StepResult:
        """
        STEP 6: Persist workflow state to storage.
        
        EN: Saves workflow execution state to in-memory store (Phase 4).
        VI: Lưu trạng thái thực thi quy trình vào lưu trữ trong bộ nhớ (Giai đoạn 4).
        
        Args:
            context: UC01WorkflowContext
            workflow_state: WorkflowState to persist
        
        Returns:
            StepResult indicating persistence success
        """
        return self.persist_workflow_state(workflow_state)
    
    def build_registration_response(
        self,
        context: UC01WorkflowContext
    ) -> UC01RegistrationResponse:
        """
        STEP 7: Build UC01RegistrationResponse.
        
        EN: Constructs response object with generated IDs and state.
        VI: Xây dựng đối tượng phản hồi với ID đã tạo và trạng thái.
        
        Args:
            context: UC01WorkflowContext with response data
        
        Returns:
            UC01RegistrationResponse (Pydantic model)
        """
        return UC01RegistrationResponse(
            status="success",
            message="Business registration submitted successfully. Review within 3 business days.",
            registration_id=context.registration_id,
            enterprise_code=context.enterprise_code,
            tax_code=context.tax_code,
            state=context.current_state.value,
            submitted_at=context.response_data["submitted_at"],
            review_deadline=context.response_data["review_deadline"],
            workflow_id=context.workflow_id
        )
    
    # ========================================================================
    # HELPER METHODS
    # ========================================================================
    
    def generate_enterprise_code(self) -> str:
        """
        Generate 13-digit enterprise code.
        
        Returns:
            Enterprise code (format: NNNNNNNNNNNNN)
        
        Phase 4: Simple sequential code
        Phase 5: Real DPI code generation algorithm
        """
        sequence = self.store.count() + 1
        return f"{sequence:013d}"
    
    def generate_tax_code(self) -> str:
        """
        Generate 10-digit tax code.
        
        Returns:
            Tax code (format: NNNNNNNNNN)
        
        Phase 4: Simple sequential code
        Phase 5: Real tax authority code generation
        """
        sequence = self.store.count() + 1
        return f"{sequence:010d}"
    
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

def get_uc01_orchestrator() -> UC01RegistrationWorkflow:
    """
    FastAPI dependency for UC01 workflow orchestrator.
    
    Usage in router:
        @router.post("/register")
        async def register_business(
            request: UC01BusinessRegistrationRequest,
            orchestrator: UC01RegistrationWorkflow = Depends(get_uc01_orchestrator)
        ):
            # ... create context ...
            result = await orchestrator.execute(context)
            return result.response
    """
    return UC01RegistrationWorkflow()

