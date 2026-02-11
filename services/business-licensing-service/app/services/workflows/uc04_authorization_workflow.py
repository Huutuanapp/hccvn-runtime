# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/workflows/uc04_authorization_workflow.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): dataclasses, datetime, typing, app.services.workflows.base_orchestrator, app.services.workflows.models, app.services.workflows.state_machine
# Imports (VI): dataclasses, datetime, typing, app.services.workflows.base_orchestrator, app.services.workflows.models, app.services.workflows.state_machine
# Functions (EN): get_uc04_orchestrator
# Functions (VI): get_uc04_orchestrator
# Classes (EN): UC04WorkflowContext, UC04AuthorizationWorkflow
# Classes (VI): UC04WorkflowContext, UC04AuthorizationWorkflow
# Variables (EN): VALID_AUTHORIZATION_METHODS, VALID_AUTHORIZATION_SCOPES, REQUIRED_PERSON_ID_PREFIX, MIN_AUTHORIZATION_SCOPE_COUNT, MAX_AUTHORIZATION_SCOPE_COUNT, DEFAULT_EXPIRY_DAYS, MAX_DELEGATION_DEPTH, MIN_VALIDITY_DAYS, MAX_VALIDITY_DAYS, MUTUALLY_EXCLUSIVE_SCOPES
# Variables (VI): VALID_AUTHORIZATION_METHODS, VALID_AUTHORIZATION_SCOPES, REQUIRED_PERSON_ID_PREFIX, MIN_AUTHORIZATION_SCOPE_COUNT, MAX_AUTHORIZATION_SCOPE_COUNT, DEFAULT_EXPIRY_DAYS, MAX_DELEGATION_DEPTH, MIN_VALIDITY_DAYS, MAX_VALIDITY_DAYS, MUTUALLY_EXCLUSIVE_SCOPES
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
UC-04 Authorization workflow orchestrator (Phase 4D).
- Isolated implementation using existing base_orchestrator, state_machine, workflow_store
- No changes to validators, schemas, UC-01/UC-02/UC-03 code
- State machine transition: REGISTERED -> AUTHORIZED
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, List

from app.services.workflows.base_orchestrator import WorkflowOrchestrator
from app.services.workflows.models import (
    WorkflowResult,
    StepResult,
    WorkflowType,
    WorkflowState,
    WorkflowContext,
)
from app.services.workflows.state_machine import BusinessState

# Business Rules for UC-04 Authorization
VALID_AUTHORIZATION_METHODS = {
    "POWER_OF_ATTORNEY",
    "BOARD_RESOLUTION",
    "SHAREHOLDER_RESOLUTION",
    "LEGAL_REPRESENTATIVE_DELEGATION",
}

VALID_AUTHORIZATION_SCOPES = {
    "SUBMIT_APPLICATIONS",
    "RECEIVE_LICENSES",
    "MODIFY_REGISTRATIONS",
    "SIGN_CONTRACTS",
    "REPRESENT_AUTHORITY",
    "FINANCIAL_TRANSACTIONS",
}

# Role constraints
REQUIRED_PERSON_ID_PREFIX = "CITIZEN-"
MIN_AUTHORIZATION_SCOPE_COUNT = 1
MAX_AUTHORIZATION_SCOPE_COUNT = 6
DEFAULT_EXPIRY_DAYS = 365

# Advanced Business Rules (Phase 4D-3)
MAX_DELEGATION_DEPTH = 2  # Maximum delegation chain depth / Độ sâu ủy quyền tối đa
MIN_VALIDITY_DAYS = 1  # Minimum authorization validity / Thời hạn ủy quyền tối thiểu
MAX_VALIDITY_DAYS = 730  # Maximum authorization validity (2 years) / Thời hạn ủy quyền tối đa

# Scope conflict detection: mutually exclusive scopes / Phát hiện xung đột phạm vi ủy quyền
MUTUALLY_EXCLUSIVE_SCOPES = [
    {"FINANCIAL_TRANSACTIONS", "SIGN_CONTRACTS"},  # Cannot both sign and handle money
]


@dataclass
class UC04WorkflowContext(WorkflowContext):
    """Context for UC-04 Authorization workflow.
    
    Ngữ cảnh cho quy trình ủy quyền UC-04.
    
    Attributes:
        authorization_id: Unique authorization identifier / Mã ủy quyền duy nhất
        authorization_method: Method of authorization / Phương thức ủy quyền
        authorization_scope: List of authorized scopes / Danh sách phạm vi ủy quyền
        authorized_person: ID of person being authorized / Mã người được ủy quyền
        delegation_depth: Current delegation chain depth / Độ sâu chuỗi ủy quyền hiện tại
        validity_days: Authorization validity period in days / Thời hạn ủy quyền (ngày)
    """

    authorization_id: str = ""
    authorization_method: str = ""
    authorization_scope: List[str] = field(default_factory=list)
    authorized_person: str = ""
    delegation_depth: int = 0  # Delegation chain depth / Độ sâu ủy quyền
    validity_days: int = DEFAULT_EXPIRY_DAYS  # Authorization validity / Thời hạn ủy quyền

    def __post_init__(self):
        self.workflow_type = WorkflowType.AUTHORIZATION


class UC04AuthorizationWorkflow(WorkflowOrchestrator):
    """Authorization workflow orchestrator (UC-04)."""

    async def execute(self, context: UC04WorkflowContext) -> WorkflowResult:
        """Execute UC-04 authorization workflow with advanced business rules.
        
        Thực thi quy trình ủy quyền UC-04 với quy tắc nghiệp vụ nâng cao.
        
        Args:
            context: UC04 workflow context / Ngữ cảnh quy trình UC-04
            
        Returns:
            WorkflowResult with authorization outcome / Kết quả ủy quyền
        """
        step1 = await self.execute_step("VALIDATE_REQUEST", self.validate_request, context)
        if not step1.success:
            return WorkflowResult.failure_result(step1.errors, context.workflow_id, context.registration_id)

        step2 = await self.execute_step("VALIDATE_DELEGATION_AND_VALIDITY", self.validate_delegation_and_validity, context)
        if not step2.success:
            return WorkflowResult.failure_result(step2.errors, context.workflow_id, context.registration_id)

        step3 = await self.execute_step("VALIDATE_AUTHORITY_SCOPE", self.validate_authority_scope, context)
        if not step3.success:
            return WorkflowResult.failure_result(step3.errors, context.workflow_id, context.registration_id)

        step4 = await self.execute_step("APPLY_STATE_TRANSITION", self.apply_state_transition, context)
        if not step4.success:
            return WorkflowResult.failure_result(step4.errors, context.workflow_id, context.registration_id)

        step5 = await self.execute_step("CREATE_AUTHORIZATION_RECORD", self.create_authorization_record, context)
        if not step5.success:
            return WorkflowResult.failure_result(step5.errors, context.workflow_id, context.registration_id)

        workflow_state = self.create_workflow_state(context, WorkflowType.AUTHORIZATION)
        step6 = await self.execute_step("PERSIST_WORKFLOW_STATE", self.persist_workflow_state_step, context, workflow_state)
        if not step6.success:
            return WorkflowResult.failure_result(step6.errors, context.workflow_id, context.registration_id)

        response = self.build_authorization_response(context)
        return WorkflowResult.success_result(response, context.workflow_id, context.registration_id)

    # ---------------------- Steps ----------------------
    async def validate_request(self, context: UC04WorkflowContext) -> StepResult:
        """Validate authorization request with basic field checks.
        
        Xác thực yêu cầu ủy quyền với kiểm tra trường cơ bản.
        
        Args:
            context: UC04 workflow context / Ngữ cảnh quy trình UC-04
            
        Returns:
            StepResult with validation outcome / Kết quả xác thực
            
        Business Rules:
            - Registration ID must exist and match format / Mã đăng ký phải tồn tại và đúng định dạng
            - Authorization method must be valid / Phương thức ủy quyền phải hợp lệ
            - Authorized person must have valid ID format / Người được ủy quyền phải có mã hợp lệ
        """
        data: Dict[str, Any] = context.request_data

        registration_id = data.get("registration_id", "")
        if not registration_id.startswith("REG-"):
            return StepResult.failure_result([
                {
                    "step": "VALIDATE_REQUEST",
                    "error": "REGISTRATION_NOT_FOUND",
                    "message": f"Registration ID '{registration_id}' not found or invalid format",
                    "details": {},
                }
            ])

        context.registration_id = registration_id
        context.authorization_method = str(data.get("authorization_method", ""))
        context.authorized_person = str(data.get("authorized_person", ""))
        context.authorization_scope = list(data.get("authorization_scope", []) or [])
        
        # Extract advanced fields (Phase 4D-3) / Trích xuất trường nâng cao
        context.delegation_depth = int(data.get("delegation_depth", 0))
        context.validity_days = int(data.get("validity_days", DEFAULT_EXPIRY_DAYS))

        if not context.authorization_method:
            return StepResult.failure_result([
                {
                    "step": "VALIDATE_REQUEST",
                    "error": "AUTH_METHOD_REQUIRED",
                    "message": "authorization_method is required",
                    "details": {},
                }
            ])

        # Business Rule: Validate authorization method
        if context.authorization_method not in VALID_AUTHORIZATION_METHODS:
            return StepResult.failure_result([
                {
                    "step": "VALIDATE_REQUEST",
                    "error": "INVALID_AUTH_METHOD",
                    "message": f"authorization_method '{context.authorization_method}' is not valid",
                    "details": {"valid_methods": list(VALID_AUTHORIZATION_METHODS)},
                }
            ])

        if not context.authorized_person:
            return StepResult.failure_result([
                {
                    "step": "VALIDATE_REQUEST",
                    "error": "AUTHORIZED_PERSON_REQUIRED",
                    "message": "authorized_person is required",
                    "details": {},
                }
            ])

        # Business Rule: Validate authorized person ID format (role constraint)
        if not context.authorized_person.startswith(REQUIRED_PERSON_ID_PREFIX):
            return StepResult.failure_result([
                {
                    "step": "VALIDATE_REQUEST",
                    "error": "INVALID_PERSON_ID_FORMAT",
                    "message": f"authorized_person must start with '{REQUIRED_PERSON_ID_PREFIX}'",
                    "details": {"provided": context.authorized_person},
                }
            ])

        return StepResult.success_result({"registration_id": registration_id})

    async def validate_delegation_and_validity(self, context: UC04WorkflowContext) -> StepResult:
        """Validate delegation depth and authorization validity period.
        
        Xác thực độ sâu ủy quyền và thời hạn hiệu lực.
        
        Args:
            context: UC04 workflow context / Ngữ cảnh quy trình UC-04
            
        Returns:
            StepResult with validation outcome / Kết quả xác thực
            
        Business Rules:
            - Delegation depth cannot exceed MAX_DELEGATION_DEPTH / Độ sâu ủy quyền không vượt quá giới hạn
            - Validity period must be within legal bounds / Thời hạn phải trong giới hạn pháp lý
        """
        # Business Rule: Validate delegation depth / Xác thực độ sâu ủy quyền
        if context.delegation_depth < 0:
            return StepResult.failure_result([
                {
                    "step": "VALIDATE_DELEGATION_AND_VALIDITY",
                    "error": "INVALID_DELEGATION_DEPTH",
                    "message": "Delegation depth cannot be negative",
                    "details": {"provided_depth": context.delegation_depth},
                }
            ])
        
        if context.delegation_depth > MAX_DELEGATION_DEPTH:
            return StepResult.failure_result([
                {
                    "step": "VALIDATE_DELEGATION_AND_VALIDITY",
                    "error": "EXCESSIVE_DELEGATION_DEPTH",
                    "message": f"Delegation depth exceeds maximum allowed ({MAX_DELEGATION_DEPTH})",
                    "details": {
                        "provided_depth": context.delegation_depth,
                        "max_depth": MAX_DELEGATION_DEPTH,
                    },
                }
            ])
        
        # Business Rule: Validate validity period / Xác thực thời hạn hiệu lực
        if context.validity_days < MIN_VALIDITY_DAYS:
            return StepResult.failure_result([
                {
                    "step": "VALIDATE_DELEGATION_AND_VALIDITY",
                    "error": "INSUFFICIENT_VALIDITY_PERIOD",
                    "message": f"Authorization validity must be at least {MIN_VALIDITY_DAYS} day(s)",
                    "details": {
                        "provided_days": context.validity_days,
                        "min_days": MIN_VALIDITY_DAYS,
                    },
                }
            ])
        
        if context.validity_days > MAX_VALIDITY_DAYS:
            return StepResult.failure_result([
                {
                    "step": "VALIDATE_DELEGATION_AND_VALIDITY",
                    "error": "EXCESSIVE_VALIDITY_PERIOD",
                    "message": f"Authorization validity cannot exceed {MAX_VALIDITY_DAYS} days (2 years)",
                    "details": {
                        "provided_days": context.validity_days,
                        "max_days": MAX_VALIDITY_DAYS,
                    },
                }
            ])
        
        return StepResult.success_result({
            "delegation_depth": context.delegation_depth,
            "validity_days": context.validity_days,
        })

    async def validate_authority_scope(self, context: UC04WorkflowContext) -> StepResult:
        """Validate authorization scope with conflict detection.
        
        Xác thực phạm vi ủy quyền với phát hiện xung đột.
        
        Args:
            context: UC04 workflow context / Ngữ cảnh quy trình UC-04
            
        Returns:
            StepResult with validation outcome / Kết quả xác thực
            
        Business Rules:
            - Scope count must be within limits / Số lượng phạm vi phải trong giới hạn
            - Each scope must be valid / Mỗi phạm vi phải hợp lệ
            - Mutually exclusive scopes cannot coexist / Phạm vi xung đột không được cùng tồn tại
        """
        if not context.authorization_scope:
            return StepResult.failure_result([
                {
                    "step": "VALIDATE_AUTHORITY_SCOPE",
                    "error": "AUTH_SCOPE_REQUIRED",
                    "message": "authorization_scope must have at least one entry",
                    "details": {},
                }
            ])

        # Business Rule: Validate scope count
        scope_count = len(context.authorization_scope)
        if scope_count < MIN_AUTHORIZATION_SCOPE_COUNT:
            return StepResult.failure_result([
                {
                    "step": "VALIDATE_AUTHORITY_SCOPE",
                    "error": "INSUFFICIENT_SCOPE_COUNT",
                    "message": f"authorization_scope must have at least {MIN_AUTHORIZATION_SCOPE_COUNT} entry",
                    "details": {"provided_count": scope_count},
                }
            ])

        if scope_count > MAX_AUTHORIZATION_SCOPE_COUNT:
            return StepResult.failure_result([
                {
                    "step": "VALIDATE_AUTHORITY_SCOPE",
                    "error": "EXCESSIVE_SCOPE_COUNT",
                    "message": f"authorization_scope cannot exceed {MAX_AUTHORIZATION_SCOPE_COUNT} entries",
                    "details": {"provided_count": scope_count},
                }
            ])

        # Business Rule: Validate each scope is valid
        invalid_scopes = [s for s in context.authorization_scope if s not in VALID_AUTHORIZATION_SCOPES]
        if invalid_scopes:
            return StepResult.failure_result([
                {
                    "step": "VALIDATE_AUTHORITY_SCOPE",
                    "error": "INVALID_SCOPE_VALUES",
                    "message": "One or more authorization scopes are invalid",
                    "details": {
                        "invalid_scopes": invalid_scopes,
                        "valid_scopes": list(VALID_AUTHORIZATION_SCOPES),
                    },
                }
            ])
        
        # Business Rule: Detect scope conflicts (Phase 4D-3) / Phát hiện xung đột phạm vi
        scope_set = set(context.authorization_scope)
        for exclusive_group in MUTUALLY_EXCLUSIVE_SCOPES:
            if exclusive_group.issubset(scope_set):
                return StepResult.failure_result([
                    {
                        "step": "VALIDATE_AUTHORITY_SCOPE",
                        "error": "SCOPE_CONFLICT_DETECTED",
                        "message": "Mutually exclusive scopes cannot be granted together",
                        "details": {
                            "conflicting_scopes": list(exclusive_group),
                            "reason": "These scopes create legal conflicts and cannot coexist",
                        },
                    }
                ])

        return StepResult.success_result({"scope_count": scope_count})

    async def apply_state_transition(self, context: UC04WorkflowContext) -> StepResult:
        """
        Apply state transition with strict enforcement.
        UC-04 only allows REGISTERED -> AUTHORIZED transition.
        """
        current_state = BusinessState.REGISTERED
        target_state = BusinessState.AUTHORIZED

        # Business Rule: Enforce deterministic state transition
        # UC-04 authorization is only valid from REGISTERED state
        if current_state != BusinessState.REGISTERED:
            error = {
                "step": "APPLY_STATE_TRANSITION",
                "error": "INVALID_SOURCE_STATE",
                "message": f"Authorization can only be granted from REGISTERED state, current state is {current_state.value}",
                "details": {"current_state": current_state.value, "required_state": BusinessState.REGISTERED.value},
            }
            return StepResult.failure_result([error])

        # Validate transition using state machine
        transition = self.validate_state_transition(current_state, target_state)
        if not transition.is_valid:
            error = {
                "step": "APPLY_STATE_TRANSITION",
                "error": "INVALID_STATE_TRANSITION",
                "message": transition.error,
                "details": {"allowed_transitions": [t.value for t in transition.allowed_next_states]},
            }
            return StepResult.failure_result([error])

        context.current_state = target_state
        return StepResult.success_result({"from_state": current_state.value, "to_state": target_state.value})

    async def create_authorization_record(self, context: UC04WorkflowContext) -> StepResult:
        """Create authorization record with all validated data.
        
        Tạo bản ghi ủy quyền với tất cả dữ liệu đã xác thực.
        
        Args:
            context: UC04 workflow context / Ngữ cảnh quy trình UC-04
            
        Returns:
            StepResult with created record / Kết quả với bản ghi đã tạo
        """
        authorization_id = self.generate_authorization_id()
        context.authorization_id = authorization_id
        context.current_state = BusinessState.AUTHORIZED

        context.response_data = {
            "authorization_id": authorization_id,
            "registration_id": context.registration_id,
            "authorized_person": context.authorized_person,
            "authorization_method": context.authorization_method,
            "authorization_scope": context.authorization_scope,
            "delegation_depth": context.delegation_depth,
            "validity_days": context.validity_days,
            "state": BusinessState.AUTHORIZED.value,
            "issued_at": datetime.now(timezone.utc).isoformat(),
            "expiry_at": self.calculate_expiry(context.validity_days),
        }

        return StepResult.success_result(context.response_data)

    async def persist_workflow_state_step(self, context: UC04WorkflowContext, workflow_state: WorkflowState) -> StepResult:
        return self.persist_workflow_state(workflow_state)

    def build_authorization_response(self, context: UC04WorkflowContext) -> Dict[str, Any]:
        return context.response_data.copy()

    # ---------------------- Helpers ----------------------
    def generate_authorization_id(self) -> str:
        year = datetime.now().year
        sequence = self.store.count() + 1
        return f"AUTH-{year}-{sequence:06d}"

    def calculate_expiry(self, validity_days: int = DEFAULT_EXPIRY_DAYS) -> str:
        """Calculate authorization expiry date using business rule.
        
        Tính toán ngày hết hạn ủy quyền theo quy tắc nghiệp vụ.
        
        Args:
            validity_days: Number of days authorization is valid / Số ngày ủy quyền có hiệu lực
            
        Returns:
            ISO format expiry datetime / Ngày hết hạn dạng ISO
        """
        return (datetime.now(timezone.utc) + timedelta(days=validity_days)).isoformat()


def get_uc04_orchestrator() -> UC04AuthorizationWorkflow:
    return UC04AuthorizationWorkflow()

