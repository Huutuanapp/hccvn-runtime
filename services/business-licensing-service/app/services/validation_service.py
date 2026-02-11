# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/validation_service.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, uuid, datetime, app.services.state_machine_service
# Imports (VI): typing, uuid, datetime, app.services.state_machine_service
# Functions (EN): none
# Functions (VI): none
# Classes (EN): ValidationError, ValidationService
# Classes (VI): ValidationError, ValidationService
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File: services/business-licensing-service/app/services/validation_service.py
# PHASE 6 – SERVICE LAYER (BUSINESS RULES)
# BUSINESS LOGIC ONLY – VALIDATION RULES AND BUSINESS CONSTRAINTS

"""
Validation Service
Dịch vụ xác thực

Implements business validation rules for procedure data.
Triển khai các quy tắc xác thực nghiệp vụ cho dữ liệu thủ tục.

Validates required fields, business rules, and state transition constraints.
Xác thực các trường bắt buộc, quy tắc nghiệp vụ và ràng buộc chuyển đổi trạng thái.
"""

from typing import Dict, List, Optional, Any
from uuid import UUID
from datetime import datetime

from app.services.state_machine_service import StateMachineService, ActorType


class ValidationError:
    """
    Validation error container.
    Container lỗi xác thực.
    """
    def __init__(self, field: str, message: str, code: str):
        self.field = field
        self.message = message
        self.code = code

    def to_dict(self) -> Dict[str, str]:
        return {
            "field": self.field,
            "message": self.message,
            "code": self.code
        }


class ValidationService:
    """
    Validation service for business licensing procedures.
    Dịch vụ xác thực cho các thủ tục cấp phép kinh doanh.

    Enforces required fields, business rules, and transition constraints.
    Thực thi các trường bắt buộc, quy tắc nghiệp vụ và ràng buộc chuyển đổi.
    """

    def __init__(self, state_machine_service: StateMachineService):
        """
        Initialize validation service.
        Khởi tạo dịch vụ xác thực.

        Args:
            state_machine_service: State machine service instance
        """
        self.state_machine = state_machine_service

    def validate_required_fields(self, data: Dict[str, Any]) -> List[ValidationError]:
        """
        Validate required fields for procedure creation.
        Xác thực các trường bắt buộc cho việc tạo thủ tục.

        Args:
            data: Procedure data dictionary / Từ điển dữ liệu thủ tục

        Returns:
            List of validation errors / Danh sách lỗi xác thực
        """
        errors = []
        required_fields = ["request_id", "procedure_code", "payload"]

        for field in required_fields:
            if field not in data or data[field] is None:
                errors.append(ValidationError(
                    field=field,
                    message=f"Field '{field}' is required",
                    code="REQUIRED_FIELD_MISSING"
                ))

        # Validate request_id is UUID format
        if "request_id" in data and data["request_id"] is not None:
            try:
                if isinstance(data["request_id"], str):
                    UUID(data["request_id"])
            except ValueError:
                errors.append(ValidationError(
                    field="request_id",
                    message="Field 'request_id' must be a valid UUID",
                    code="INVALID_UUID_FORMAT"
                ))

        # Validate procedure_code format
        if "procedure_code" in data and data["procedure_code"] is not None:
            if not isinstance(data["procedure_code"], str) or not data["procedure_code"].strip():
                errors.append(ValidationError(
                    field="procedure_code",
                    message="Field 'procedure_code' must be a non-empty string",
                    code="INVALID_PROCEDURE_CODE"
                ))

        # Validate payload is dict
        if "payload" in data and data["payload"] is not None:
            if not isinstance(data["payload"], dict):
                errors.append(ValidationError(
                    field="payload",
                    message="Field 'payload' must be a dictionary",
                    code="INVALID_PAYLOAD_FORMAT"
                ))

        return errors

    def validate_business_rules(self, procedure_code: str, payload: Dict[str, Any]) -> List[ValidationError]:
        """
        Validate business-specific rules for procedure.
        Xác thực các quy tắc nghiệp vụ cụ thể cho thủ tục.

        Args:
            procedure_code: Procedure code / Mã thủ tục
            payload: Procedure payload data / Dữ liệu payload thủ tục

        Returns:
            List of validation errors / Danh sách lỗi xác thực
        """
        errors = []

        # Validate procedure code is recognized
        valid_procedure_codes = [
            "CAPITAL_CHANGE",
            "CHANGE_BUSINESS_LINES",
            "DISSOLUTION",
            "HEADQUARTERS_CHANGE",
            "LEGAL_REPRESENTATIVE_CHANGE",
            "MEMBER_SHAREHOLDER_CHANGE",
            "RESUMPTION",
            "TEMPORARY_SUSPENSION",
            "REGISTRATION",
            "AMENDMENT",
            "TERMINATION",
            "AUTHORIZATION",
        ]

        if procedure_code not in valid_procedure_codes:
            errors.append(ValidationError(
                field="procedure_code",
                message=f"Unknown procedure code: {procedure_code}",
                code="UNKNOWN_PROCEDURE_CODE"
            ))

        # Validate payload contains required business data
        if not payload or len(payload) == 0:
            errors.append(ValidationError(
                field="payload",
                message="Payload must contain business data",
                code="EMPTY_PAYLOAD"
            ))

        return errors

    def validate_transition_allowed(
        self,
        current_status: str,
        new_status: str,
        actor: ActorType
    ) -> List[ValidationError]:
        """
        Validate if status transition is allowed.
        Xác thực xem chuyển đổi trạng thái có được phép không.

        Args:
            current_status: Current procedure status / Trạng thái thủ tục hiện tại
            new_status: Target status / Trạng thái đích
            actor: Actor performing transition / Tác nhân thực hiện chuyển đổi

        Returns:
            List of validation errors / Danh sách lỗi xác thực
        """
        errors = []

        is_valid, error_message = self.state_machine.validate_transition(
            current_status, new_status, actor
        )

        if not is_valid:
            errors.append(ValidationError(
                field="status",
                message=error_message,
                code="INVALID_STATUS_TRANSITION"
            ))

        return errors

    def validate_procedure_data(self, data: Dict[str, Any]) -> List[ValidationError]:
        """
        Comprehensive validation of procedure data.
        Xác thực toàn diện dữ liệu thủ tục.

        Args:
            data: Complete procedure data / Dữ liệu thủ tục đầy đủ

        Returns:
            List of all validation errors / Danh sách tất cả lỗi xác thực
        """
        errors = []

        # Validate required fields
        errors.extend(self.validate_required_fields(data))

        # If required fields pass, validate business rules
        if not errors:
            procedure_code = data.get("procedure_code")
            payload = data.get("payload", {})
            errors.extend(self.validate_business_rules(procedure_code, payload))

        return errors

    def is_valid(self, errors: List[ValidationError]) -> bool:
        """
        Check if validation passed (no errors).
        Kiểm tra xem xác thực có vượt qua không (không có lỗi).

        Args:
            errors: List of validation errors / Danh sách lỗi xác thực

        Returns:
            bool: True if no errors / True nếu không có lỗi
        """
        return len(errors) == 0

    def get_error_summary(self, errors: List[ValidationError]) -> Dict[str, Any]:
        """
        Get summary of validation errors.
        Lấy tóm tắt các lỗi xác thực.

        Args:
            errors: List of validation errors / Danh sách lỗi xác thực

        Returns:
            Dict containing error summary / Dict chứa tóm tắt lỗi
        """
        return {
            "error_count": len(errors),
            "errors": [error.to_dict() for error in errors]
        }