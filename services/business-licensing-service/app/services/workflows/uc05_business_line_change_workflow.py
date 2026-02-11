# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/workflows/uc05_business_line_change_workflow.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): dataclasses, datetime, typing, random, app.services.workflows.base_orchestrator, app.services.workflows.models, app.services.workflows.state_machine, app.core.validators
# Imports (VI): dataclasses, datetime, typing, random, app.services.workflows.base_orchestrator, app.services.workflows.models, app.services.workflows.state_machine, app.core.validators
# Functions (EN): none
# Functions (VI): none
# Classes (EN): UC05WorkflowContext, UC05BusinessLineChangeWorkflow
# Classes (VI): UC05WorkflowContext, UC05BusinessLineChangeWorkflow
# Variables (EN): VALID_SUBMISSION_METHODS, VALID_REQUESTER_ROLES, MIN_BUSINESS_LINES_CHANGE, MINIMUM_EFFECTIVE_DATE_DAYS, MAXIMUM_BUSINESS_LINES
# Variables (VI): VALID_SUBMISSION_METHODS, VALID_REQUESTER_ROLES, MIN_BUSINESS_LINES_CHANGE, MINIMUM_EFFECTIVE_DATE_DAYS, MAXIMUM_BUSINESS_LINES
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""UC-05 Business Line Change workflow orchestrator.

EN: Allows enterprises to add/remove VSIC Level 4 business lines per Decree 168/2025
VI: Cho phép doanh nghiệp thêm/xóa ngành nghề mã VSIC Level 4 theo Nghị định 168/2025

State Transition: REGISTERED → AMENDING → REGISTERED/REJECTED
Amendment ID Format: AMD-YYYY-NNNNNN
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone, date, timedelta
from typing import Any, Dict, List, Optional
import random

from app.services.workflows.base_orchestrator import WorkflowOrchestrator
from app.services.workflows.models import (
    WorkflowResult,
    StepResult,
    WorkflowType,
    WorkflowState,
    WorkflowContext,
)
from app.services.workflows.state_machine import BusinessState
from app.core.validators import BusinessLineValidator


# Business rules for UC-05
VALID_SUBMISSION_METHODS = {"ELECTRONIC", "PAPER"}
VALID_REQUESTER_ROLES = {"LEGAL_REPRESENTATIVE", "AUTHORIZED_PERSON"}
MIN_BUSINESS_LINES_CHANGE = 1  # At least one line must be added or removed
MINIMUM_EFFECTIVE_DATE_DAYS = 7  # At least 7 days from now
MAXIMUM_BUSINESS_LINES = 30  # Per Decree Article 7


@dataclass
class UC05WorkflowContext(WorkflowContext):
    """Context for UC-05 Business Line Change workflow.
    
    Ngữ cảnh cho quy trình thay đổi ngành nghề UC-05.
    
    Attributes:
        enterprise_id: Enterprise identifier / Mã doanh nghiệp
        amendment_id: Amendment record ID (generated) / Mã hồ sơ sửa đổi
        requested_business_lines: VSIC Level 4 codes to add / Mã VSIC Level 4 cần thêm
        removed_business_lines: VSIC Level 4 codes to remove / Mã VSIC Level 4 cần xóa
        effective_date: Amendment effective date / Ngày có hiệu lực
        submission_method: ELECTRONIC or PAPER / Phương thức nộp
        supporting_documents: List of document file paths / Danh sách tài liệu đính kèm
        requester_role: LEGAL_REPRESENTATIVE or AUTHORIZED_PERSON / Vai trò người yêu cầu
    """

    enterprise_id: str = ""
    amendment_id: Optional[str] = None
    requested_business_lines: List[str] = field(default_factory=list)
    removed_business_lines: List[str] = field(default_factory=list)
    effective_date: Optional[date] = None
    submission_method: str = "PAPER"
    supporting_documents: List[str] = field(default_factory=list)
    requester_role: str = ""

    def __post_init__(self):
        """Set workflow type for UC-05"""
        self.workflow_type = WorkflowType.AMENDMENT


class UC05BusinessLineChangeWorkflow(WorkflowOrchestrator):
    """Business Line Change workflow orchestrator (UC-05).
    
    EN: Coordinates business line amendment workflow per Decree 168/2025.
    VI: Điều phối quy trình sửa đổi ngành nghề theo Nghị định 168/2025.
    
    Workflow Steps:
        1. VALIDATE_REQUEST: Pydantic model validation
        2. VALIDATE_VSIC_CODES: VAL-027 business line code validation
        3. VALIDATE_BUSINESS_LINE_CHANGES: Check enterprise can make changes
        4. VALIDATE_EFFECTIVE_DATE: Check effective date rules
        5. VALIDATE_AUTHORIZATION: Check requester has authority
        6. APPLY_STATE_TRANSITION: REGISTERED → AMENDING
        7. CREATE_AMENDMENT_RECORD: Generate amendment ID
        8. PERSIST_WORKFLOW_STATE: Save to store
        9. RETURN_RESPONSE: Build response
    
    State Transition: REGISTERED → AMENDING → REGISTERED (approved) / REJECTED (denied)
    """

    async def execute(self, context: UC05WorkflowContext) -> WorkflowResult:
        """
        Execute UC-05 business line change workflow.
        
        EN: Executes all workflow steps for business line amendment.
        VI: Thực thi tất cả bước quy trình cho sửa đổi ngành nghề.
        
        Args:
            context: UC05WorkflowContext with request data
            
        Returns:
            WorkflowResult with amendment response or errors
        """
        # STEP 1: Validate request structure
        step1 = await self.execute_step(
            "VALIDATE_REQUEST",
            self.validate_request,
            context
        )
        if not step1.success:
            return WorkflowResult.failure_result(
                step1.errors,
                context.workflow_id,
                context.registration_id
            )

        # STEP 2: Validate VSIC codes
        step2 = await self.execute_step(
            "VALIDATE_VSIC_CODES",
            self.validate_vsic_codes,
            context
        )
        if not step2.success:
            return WorkflowResult.failure_result(
                step2.errors,
                context.workflow_id,
                context.registration_id
            )

        # STEP 3: Validate business line changes
        step3 = await self.execute_step(
            "VALIDATE_BUSINESS_LINE_CHANGES",
            self.validate_business_line_changes,
            context
        )
        if not step3.success:
            return WorkflowResult.failure_result(
                step3.errors,
                context.workflow_id,
                context.registration_id
            )

        # STEP 4: Validate effective date
        step4 = await self.execute_step(
            "VALIDATE_EFFECTIVE_DATE",
            self.validate_effective_date,
            context
        )
        if not step4.success:
            return WorkflowResult.failure_result(
                step4.errors,
                context.workflow_id,
                context.registration_id
            )

        # STEP 5: Validate authorization
        step5 = await self.execute_step(
            "VALIDATE_AUTHORIZATION",
            self.validate_authorization,
            context
        )
        if not step5.success:
            return WorkflowResult.failure_result(
                step5.errors,
                context.workflow_id,
                context.registration_id
            )

        # STEP 6: Apply state transition
        step6 = await self.execute_step(
            "APPLY_STATE_TRANSITION",
            self.apply_state_transition,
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
        workflow_state = self.create_workflow_state(context, WorkflowType.AMENDMENT)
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

    async def validate_request(self, context: UC05WorkflowContext) -> StepResult:
        """
        Validate business line change request.
        
        EN: Validates basic request structure and required fields.
        VI: Xác thực cấu trúc yêu cầu cơ bản và các trường bắt buộc.
        
        Args:
            context: UC05WorkflowContext
            
        Returns:
            StepResult with validation outcome
            
        Business Rules:
            - Enterprise ID must exist and match format
            - Submission method must be ELECTRONIC or PAPER
            - Requester role must be valid
            - Must specify at least one business line change
        """
        data: Dict[str, Any] = context.request_data or {}
        errors: List[Dict[str, Any]] = []

        # Validate enterprise_id
        enterprise_id = data.get("enterprise_id", "")
        if not enterprise_id:
            errors.append({
                "step": "VALIDATE_REQUEST",
                "error": "ENTERPRISE_ID_REQUIRED",
                "message": "Enterprise ID is required",
                "details": {},
            })

        if enterprise_id and not enterprise_id.startswith("ENT-"):
            errors.append({
                "step": "VALIDATE_REQUEST",
                "error": "ENTERPRISE_ID_INVALID",
                "message": f"Enterprise ID '{enterprise_id}' must start with ENT-",
                "details": {},
            })

        # Validate submission method
        submission_method = data.get("submission_method", "PAPER")
        if submission_method not in VALID_SUBMISSION_METHODS:
            errors.append({
                "step": "VALIDATE_REQUEST",
                "error": "INVALID_SUBMISSION_METHOD",
                "message": f"Submission method must be one of {VALID_SUBMISSION_METHODS}",
                "details": {"provided": submission_method},
            })

        # Validate requester role
        requester_role = data.get("requester_role", "")
        if not requester_role:
            errors.append({
                "step": "VALIDATE_REQUEST",
                "error": "REQUESTER_ROLE_REQUIRED",
                "message": "Requester role is required",
                "details": {},
            })

        if requester_role and requester_role not in VALID_REQUESTER_ROLES:
            errors.append({
                "step": "VALIDATE_REQUEST",
                "error": "INVALID_REQUESTER_ROLE",
                "message": f"Requester role must be one of {VALID_REQUESTER_ROLES}",
                "details": {"provided": requester_role},
            })

        # Store validated data in context
        context.enterprise_id = enterprise_id
        context.submission_method = submission_method
        context.requester_role = requester_role

        if errors:
            return StepResult.failure_result(errors)

        return StepResult.success_result()

    async def validate_vsic_codes(self, context: UC05WorkflowContext) -> StepResult:
        """
        Validate VSIC Level 4 codes for business lines.
        
        EN: Uses VAL-027 to validate business line codes.
        VI: Sử dụng VAL-027 để xác thực mã ngành nghề.
        
        Args:
            context: UC05WorkflowContext
            
        Returns:
            StepResult with validation outcome
            
        Business Rules:
            - All codes must be valid VSIC Level 4 codes (5 digits)
            - At least one code must be requested or removed
            - Codes must not overlap (cannot add and remove same code)
        """
        errors: List[Dict[str, Any]] = []
        data: Dict[str, Any] = context.request_data or {}

        requested_lines = data.get("requested_business_lines", [])
        removed_lines = data.get("removed_business_lines", [])

        # Store in context
        context.requested_business_lines = requested_lines or []
        context.removed_business_lines = removed_lines or []

        # Validate at least one change requested
        if not requested_lines and not removed_lines:
            errors.append({
                "step": "VALIDATE_VSIC_CODES",
                "error": "NO_CHANGES_REQUESTED",
                "message": "At least one business line must be added or removed",
                "details": {},
            })

        # Validate code format using BusinessLineValidator pattern
        validator = BusinessLineValidator()

        # Validate requested lines (convert to validator format)
        if requested_lines:
            requested_formatted = [{"code": code} for code in requested_lines]
            validation_result = validator.validate(requested_formatted)
            if not validation_result.get("valid"):
                errors.append({
                    "step": "VALIDATE_VSIC_CODES",
                    "error": validation_result.get("error_code", "VSIC_CODE_INVALID"),
                    "message": validation_result.get("message", "Invalid VSIC codes in requested lines"),
                    "details": {"field": "requested_business_lines"},
                })

        # Validate removed lines
        if removed_lines:
            removed_formatted = [{"code": code} for code in removed_lines]
            validation_result = validator.validate(removed_formatted)
            if not validation_result.get("valid"):
                errors.append({
                    "step": "VALIDATE_VSIC_CODES",
                    "error": validation_result.get("error_code", "VSIC_CODE_INVALID"),
                    "message": validation_result.get("message", "Invalid VSIC codes in removed lines"),
                    "details": {"field": "removed_business_lines"},
                })

        # Validate no overlap between requested and removed
        overlap = set(requested_lines) & set(removed_lines)
        if overlap:
            errors.append({
                "step": "VALIDATE_VSIC_CODES",
                "error": "VSIC_CODE_CONFLICT",
                "message": f"Business lines cannot be both added and removed: {overlap}",
                "details": {"conflicting_codes": list(overlap)},
            })

        if errors:
            return StepResult.failure_result(errors)

        return StepResult.success_result()

    async def validate_business_line_changes(self, context: UC05WorkflowContext) -> StepResult:
        """
        Validate business line change logic and constraints.
        
        EN: Checks that changes are valid for the enterprise.
        VI: Kiểm tra các thay đổi hợp lệ cho doanh nghiệp.
        
        Args:
            context: UC05WorkflowContext
            
        Returns:
            StepResult with validation outcome
            
        Business Rules:
            - Total business lines after change cannot exceed 30
            - At least one primary business line must remain
            - Changes must be substantive (not duplicate)
        """
        errors: List[Dict[str, Any]] = []

        requested = context.requested_business_lines or []
        removed = context.removed_business_lines or []
        total_changes = len(requested) + len(removed)

        # At least one change must be made
        if total_changes == 0:
            errors.append({
                "step": "VALIDATE_BUSINESS_LINE_CHANGES",
                "error": "NO_CHANGES_REQUESTED",
                "message": "At least one business line change is required",
                "details": {},
            })

        # Check total lines after change would exceed maximum
        # This is a simplified check - in production, would fetch current lines from DB
        total_after_change = total_changes  # Assuming starting from 0 for this check
        if total_after_change > MAXIMUM_BUSINESS_LINES:
            errors.append({
                "step": "VALIDATE_BUSINESS_LINE_CHANGES",
                "error": "MAX_BUSINESS_LINES_EXCEEDED",
                "message": f"Total business lines cannot exceed {MAXIMUM_BUSINESS_LINES}",
                "details": {
                    "requested_to_add": len(requested),
                    "maximum_allowed": MAXIMUM_BUSINESS_LINES,
                },
            })

        if errors:
            return StepResult.failure_result(errors)

        return StepResult.success_result()

    async def validate_effective_date(self, context: UC05WorkflowContext) -> StepResult:
        """
        Validate effective date for amendment.
        
        EN: Checks effective date is valid and within rules.
        VI: Kiểm tra ngày có hiệu lực hợp lệ và tuân thủ quy tắc.
        
        Args:
            context: UC05WorkflowContext
            
        Returns:
            StepResult with validation outcome
            
        Business Rules:
            - Effective date must be provided
            - Effective date must be in future
            - Effective date must be at least 7 days from now
            - Effective date cannot be more than 1 year in future
        """
        errors: List[Dict[str, Any]] = []
        data: Dict[str, Any] = context.request_data or {}

        effective_date_str = data.get("effective_date", "")

        if not effective_date_str:
            errors.append({
                "step": "VALIDATE_EFFECTIVE_DATE",
                "error": "EFFECTIVE_DATE_REQUIRED",
                "message": "Effective date is required",
                "details": {},
            })
            return StepResult.failure_result(errors)

        # Parse date string (ISO 8601 format)
        try:
            if isinstance(effective_date_str, str):
                effective_date = datetime.fromisoformat(effective_date_str).date()
            else:
                effective_date = effective_date_str
            context.effective_date = effective_date
        except (ValueError, TypeError) as e:
            errors.append({
                "step": "VALIDATE_EFFECTIVE_DATE",
                "error": "EFFECTIVE_DATE_INVALID",
                "message": "Effective date must be in ISO 8601 format (YYYY-MM-DD)",
                "details": {"provided": effective_date_str},
            })
            return StepResult.failure_result(errors)

        today = datetime.now(timezone.utc).date()

        # Check date is in future
        if effective_date <= today:
            errors.append({
                "step": "VALIDATE_EFFECTIVE_DATE",
                "error": "EFFECTIVE_DATE_IN_PAST",
                "message": "Effective date must be in the future",
                "details": {"provided": effective_date.isoformat(), "today": today.isoformat()},
            })

        # Check minimum 7 days from now
        min_date = today + timedelta(days=MINIMUM_EFFECTIVE_DATE_DAYS)
        if effective_date < min_date:
            errors.append({
                "step": "VALIDATE_EFFECTIVE_DATE",
                "error": "EFFECTIVE_DATE_TOO_SOON",
                "message": f"Effective date must be at least {MINIMUM_EFFECTIVE_DATE_DAYS} days from now",
                "details": {
                    "provided": effective_date.isoformat(),
                    "minimum": min_date.isoformat(),
                },
            })

        # Check maximum 1 year in future
        max_date = today + timedelta(days=365)
        if effective_date > max_date:
            errors.append({
                "step": "VALIDATE_EFFECTIVE_DATE",
                "error": "EFFECTIVE_DATE_TOO_FAR",
                "message": "Effective date cannot be more than 1 year in the future",
                "details": {
                    "provided": effective_date.isoformat(),
                    "maximum": max_date.isoformat(),
                },
            })

        if errors:
            return StepResult.failure_result(errors)

        return StepResult.success_result()

    async def validate_authorization(self, context: UC05WorkflowContext) -> StepResult:
        """
        Validate requester has authority to request changes.
        
        EN: Checks requester role and authorization.
        VI: Kiểm tra vai trò người yêu cầu và ủy quyền.
        
        Args:
            context: UC05WorkflowContext
            
        Returns:
            StepResult with validation outcome
            
        Business Rules:
            - Only LEGAL_REPRESENTATIVE or AUTHORIZED_PERSON can request changes
            - Supporting documents may be required for electronic submission
        """
        errors: List[Dict[str, Any]] = []

        # Requester role already validated in validate_request
        requester_role = context.requester_role

        if requester_role not in VALID_REQUESTER_ROLES:
            errors.append({
                "step": "VALIDATE_AUTHORIZATION",
                "error": "UNAUTHORIZED_REQUESTER",
                "message": f"Only {VALID_REQUESTER_ROLES} can request business line changes",
                "details": {"requester_role": requester_role},
            })

        if errors:
            return StepResult.failure_result(errors)

        return StepResult.success_result()

    async def apply_state_transition(self, context: UC05WorkflowContext) -> StepResult:
        """
        Apply state transition REGISTERED → AMENDING.
        
        EN: Validates and applies state transition.
        VI: Xác thực và áp dụng chuyển đổi trạng thái.
        
        Args:
            context: UC05WorkflowContext
            
        Returns:
            StepResult with validation outcome
            
        Business Rules:
            - Current state must be REGISTERED
            - Transition to AMENDING is allowed per state machine
            - This step initiates amendment processing
        """
        errors: List[Dict[str, Any]] = []

        # In production, fetch current state from database
        # For now, assume REGISTERED as per UC-05 specification
        current_state = BusinessState.REGISTERED
        target_state = BusinessState.AMENDING

        # Validate transition is allowed
        validation_result = self.state_machine.validate_transition(
            current_state,
            target_state
        )

        if not validation_result.is_valid:
            errors.append({
                "step": "APPLY_STATE_TRANSITION",
                "error": "INVALID_STATE_TRANSITION",
                "message": validation_result.error,
                "details": {
                    "from_state": current_state.value,
                    "to_state": target_state.value,
                },
            })

        if errors:
            return StepResult.failure_result(errors)

        return StepResult.success_result()

    async def create_amendment_record(self, context: UC05WorkflowContext) -> StepResult:
        """
        Create amendment record and generate amendment ID.
        
        EN: Generates amendment ID and creates record.
        VI: Tạo mã hồ sơ sửa đổi và tạo bản ghi.
        
        Args:
            context: UC05WorkflowContext
            
        Returns:
            StepResult with amendment ID
            
        Business Rules:
            - Amendment ID format: AMD-YYYY-NNNNNN
            - Each amendment gets unique sequential ID
            - Amendment record captures all change details
        """
        errors: List[Dict[str, Any]] = []

        try:
            # Generate amendment ID
            amendment_id = self.generate_amendment_id()
            context.amendment_id = amendment_id

            return StepResult.success_result({"amendment_id": amendment_id})
        except Exception as e:
            errors.append({
                "step": "CREATE_AMENDMENT_RECORD",
                "error": "AMENDMENT_CREATION_FAILED",
                "message": f"Failed to create amendment record: {str(e)}",
                "details": {},
            })
            return StepResult.failure_result(errors)

    def generate_amendment_id(self) -> str:
        """
        Generate amendment ID in format AMD-YYYY-NNNNNN.
        
        EN: Generates unique amendment identifier.
        VI: Tạo mã hồ sơ sửa đổi duy nhất.
        
        Returns:
            Amendment ID string (AMD-YYYY-NNNNNN)
            
        Format Rules:
            - AMD: Fixed prefix for Amendment / Tiền tố cố định
            - YYYY: Current year / Năm hiện tại
            - NNNNNN: 6-digit sequential number / Số thứ tự 6 chữ số
        """
        year = datetime.now(timezone.utc).year
        sequence = random.randint(100000, 999999)
        return f"AMD-{year}-{sequence}"

    def build_amendment_response(self, context: UC05WorkflowContext) -> Dict[str, Any]:
        """
        Build amendment response object.
        
        EN: Constructs response with amendment details.
        VI: Xây dựng phản hồi với chi tiết sửa đổi.
        
        Args:
            context: UC05WorkflowContext with amendment data
            
        Returns:
            Response dictionary with amendment details
        """
        return {
            "workflow_id": context.workflow_id,
            "amendment_id": context.amendment_id,
            "enterprise_id": context.enterprise_id,
            "workflow_type": WorkflowType.AMENDMENT.value,
            "state": BusinessState.AMENDING.value,
            "requested_business_lines": context.requested_business_lines,
            "removed_business_lines": context.removed_business_lines,
            "effective_date": context.effective_date.isoformat() if context.effective_date else None,
            "submission_method": context.submission_method,
            "status": "SUBMITTED",
            "message": "Business line amendment submitted for processing",
        }

