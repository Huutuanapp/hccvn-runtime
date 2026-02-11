# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/core/audit_logger.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): logging, json, datetime, typing, enum, uuid, app.services.state_machine_service, app.core.permissions.matrix
# Imports (VI): logging, json, datetime, typing, enum, uuid, app.services.state_machine_service, app.core.permissions.matrix
# Functions (EN): none
# Functions (VI): none
# Classes (EN): AuditEventType, AuditEvent, AuditLogger
# Classes (VI): AuditEventType, AuditEvent, AuditLogger
# Variables (EN): audit_logger
# Variables (VI): audit_logger
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File: services/business-licensing-service/app/core/audit_logger.py
# PHASE 12 – AUDIT LOGGING & TRANSACTION SAFETY
# CENTRALIZED AUDIT LOGGING SERVICE

"""
Centralized Audit Logger
Hệ thống ghi âm kiểm toán tập trung

Handles all audit logging for compliance and governance.
Xử lý tất cả việc ghi âm kiểm toán để tuân thủ và quản trị.

Logs: actor, role, action, procedure_id, procedure_code, state transitions, timestamp
Ghi: tác nhân, vai trò, hành động, id thủ tục, mã thủ tục, chuyển đổi trạng thái, dấu thời gian

No PII leakage: UUIDs and codes only, no personal details.
Không rò rỉ PII: Chỉ UUID và mã, không có chi tiết cá nhân.
"""

import logging
import json
from datetime import datetime, timezone
from typing import Optional, Dict, Any
from enum import Enum
from uuid import UUID

from app.services.state_machine_service import ActorType, ProcedureStatus
from app.core.permissions.matrix import Role, Action


# ============================================================================
# AUDIT EVENT TYPES (ENUM)
# CÁC LOẠI SỰ KIỆN KIỂM TOÁN
# ============================================================================

class AuditEventType(str, Enum):
    """
    Enumeration of audit event types.
    Liệt kê các loại sự kiện kiểm toán.
    """
    PROCEDURE_CREATED = "PROCEDURE_CREATED"
    PROCEDURE_UPDATED = "PROCEDURE_UPDATED"
    STATUS_CHANGED = "STATUS_CHANGED"
    PERMISSION_DENIED = "PERMISSION_DENIED"
    VALIDATION_FAILED = "VALIDATION_FAILED"
    DUPLICATE_REQUEST_REJECTED = "DUPLICATE_REQUEST_REJECTED"
    AUTHENTICATION_FAILED = "AUTHENTICATION_FAILED"
    ERROR_OCCURRED = "ERROR_OCCURRED"
    REVIEW_TASK_CREATED = "REVIEW_TASK_CREATED"
    REVIEW_DECISION_RECORDED = "REVIEW_DECISION_RECORDED"


# ============================================================================
# AUDIT EVENT CLASS
# LỚP SỰ KIỆN KIỂM TOÁN
# ============================================================================

class AuditEvent:
    """
    Represents a single audit event.
    Đại diện cho một sự kiện kiểm toán duy nhất.

    Contains all information needed for compliance, governance, and troubleshooting.
    Chứa tất cả thông tin cần thiết để tuân thủ, quản trị và khắc phục sự cố.
    """

    def __init__(
        self,
        event_type: AuditEventType,
        actor: ActorType,
        role: Role,
        action: Action,
        procedure_id: Optional[UUID] = None,
        procedure_code: Optional[str] = None,
        state_before: Optional[str] = None,
        state_after: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        error_message: Optional[str] = None
    ):
        """
        Initialize audit event.
        Khởi tạo sự kiện kiểm toán.

        Args:
            event_type: Type of event / Loại sự kiện
            actor: Actor performing action / Tác nhân thực hiện hành động
            role: Role of actor / Vai trò của tác nhân
            action: Action being performed / Hành động được thực hiện
            procedure_id: UUID of affected procedure / UUID của thủ tục bị ảnh hưởng
            procedure_code: Code of procedure type / Mã loại thủ tục
            state_before: Previous state (for transitions) / Trạng thái trước (để chuyển đổi)
            state_after: New state (for transitions) / Trạng thái mới (để chuyển đổi)
            details: Additional context data / Dữ liệu ngữ cảnh bổ sung
            error_message: Error details if event is error / Chi tiết lỗi nếu sự kiện là lỗi
        """
        self.event_type = event_type
        self.actor = actor
        self.role = role
        self.action = action
        self.procedure_id = procedure_id
        self.procedure_code = procedure_code
        self.state_before = state_before
        self.state_after = state_after
        self.details = details or {}
        self.error_message = error_message
        self.timestamp = datetime.now(timezone.utc)

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert audit event to dictionary for logging.
        Chuyển đổi sự kiện kiểm toán thành từ điển để ghi âm.

        Returns:
            Dictionary representation / Biểu diễn từ điển
        """
        return {
            "event_type": self.event_type.value,
            "timestamp": self.timestamp.isoformat(),
            "actor": self.actor.value,
            "role": self.role.value,
            "action": self.action.value,
            "procedure_id": str(self.procedure_id) if self.procedure_id else None,
            "procedure_code": self.procedure_code,
            "state_before": self.state_before,
            "state_after": self.state_after,
            "details": self.details,
            "error_message": self.error_message
        }

    def to_json(self) -> str:
        """
        Convert audit event to JSON string for logging.
        Chuyển đổi sự kiện kiểm toán thành chuỗi JSON để ghi âm.

        Returns:
            JSON string / Chuỗi JSON
        """
        return json.dumps(self.to_dict(), ensure_ascii=False, default=str)


# ============================================================================
# CENTRALIZED AUDIT LOGGER
# HỆ THỐNG GHI ÂM KIỂM TOÁN TẬP TRUNG
# ============================================================================

class AuditLogger:
    """
    Centralized audit logger for all events.
    Hệ thống ghi âm kiểm toán tập trung cho tất cả các sự kiện.

    Responsibilities:
    - Log all state transitions for compliance
    - Log permission denials for security
    - Log validation failures for debugging
    - Enforce audit trail immutability (append-only)

    Trách nhiệm:
    - Ghi âm tất cả chuyển đổi trạng thái để tuân thủ
    - Ghi âm từ chối quyền để bảo mật
    - Ghi âm thất bại xác thực để gỡ lỗi
    - Thực thi tính không thay đổi của dấu vết kiểm toán (chỉ thêm)
    """

    def __init__(self, name: str = "hccvn_audit"):
        """
        Initialize audit logger.
        Khởi tạo hệ thống ghi âm kiểm toán.

        Args:
            name: Logger name for configuration / Tên hệ thống ghi âm để cấu hình
        """
        self.logger = logging.getLogger(name)

        # Ensure logger is configured with appropriate handlers
        # Đảm bảo hệ thống ghi âm được cấu hình với các xử lý thích hợp
        if not self.logger.handlers:
            # Console handler for development/debugging
            console_handler = logging.StreamHandler()
            console_handler.setLevel(logging.INFO)

            # File handler for persistent audit trail
            # CRITICAL: Audit logs MUST be persisted to file
            file_handler = logging.FileHandler("audit.log", encoding="utf-8")
            file_handler.setLevel(logging.INFO)

            # JSON formatter for machine-readable audit trail
            formatter = logging.Formatter('%(message)s')
            console_handler.setFormatter(formatter)
            file_handler.setFormatter(formatter)

            self.logger.addHandler(console_handler)
            self.logger.addHandler(file_handler)
            self.logger.setLevel(logging.INFO)

    def log_procedure_created(
        self,
        actor: ActorType,
        role: Role,
        procedure_id: UUID,
        procedure_code: str,
        request_id: UUID
    ) -> None:
        """
        Log procedure creation event.
        Ghi âm sự kiện tạo thủ tục.

        Args:
            actor: Actor creating procedure / Tác nhân tạo thủ tục
            role: Role of actor / Vai trò của tác nhân
            procedure_id: Created procedure ID / ID thủ tục đã tạo
            procedure_code: Procedure type code / Mã loại thủ tục
            request_id: Request ID for correlation / ID yêu cầu để tương quan
        """
        event = AuditEvent(
            event_type=AuditEventType.PROCEDURE_CREATED,
            actor=actor,
            role=role,
            action=Action.CREATE,
            procedure_id=procedure_id,
            procedure_code=procedure_code,
            details={"request_id": str(request_id)}
        )
        self.logger.info(event.to_json())

    def log_procedure_updated(
        self,
        actor: ActorType,
        role: Role,
        procedure_id: UUID,
        procedure_code: str,
        request_id: UUID
    ) -> None:
        """
        Log procedure update event.
        Ghi âm sự kiện cập nhật thủ tục.

        Args:
            actor: Actor updating procedure / Tác nhân cập nhật thủ tục
            role: Role of actor / Vai trò của tác nhân
            procedure_id: Updated procedure ID / ID thủ tục đã cập nhật
            procedure_code: Procedure type code / Mã loại thủ tục
            request_id: Request ID for correlation / ID yêu cầu để tương quan
        """
        event = AuditEvent(
            event_type=AuditEventType.PROCEDURE_UPDATED,
            actor=actor,
            role=role,
            action=Action.UPDATE,
            procedure_id=procedure_id,
            procedure_code=procedure_code,
            details={"request_id": str(request_id)}
        )
        self.logger.info(event.to_json())

    def log_status_changed(
        self,
        actor: ActorType,
        role: Role,
        procedure_id: UUID,
        procedure_code: str,
        state_before: str,
        state_after: str
    ) -> None:
        """
        Log procedure status change event.
        Ghi âm sự kiện thay đổi trạng thái thủ tục.

        COMPLIANCE CRITICAL: This event must be logged for all state transitions.
        QUAN TRỌNG TUÂN THỨ: Sự kiện này phải được ghi âm cho tất cả chuyển đổi trạng thái.

        Args:
            actor: Actor changing status / Tác nhân thay đổi trạng thái
            role: Role of actor / Vai trò của tác nhân
            procedure_id: Affected procedure ID / ID thủ tục bị ảnh hưởng
            procedure_code: Procedure type code / Mã loại thủ tục
            state_before: Previous status / Trạng thái trước đó
            state_after: New status / Trạng thái mới
        """
        event = AuditEvent(
            event_type=AuditEventType.STATUS_CHANGED,
            actor=actor,
            role=role,
            action=self._map_status_to_action(state_before, state_after),
            procedure_id=procedure_id,
            procedure_code=procedure_code,
            state_before=state_before,
            state_after=state_after
        )
        self.logger.info(event.to_json())

    def log_permission_denied(
        self,
        actor: ActorType,
        role: Role,
        action: Action,
        procedure_id: Optional[UUID] = None,
        procedure_code: Optional[str] = None,
        reason: Optional[str] = None
    ) -> None:
        """
        Log permission denial event.
        Ghi âm sự kiện từ chối quyền.

        SECURITY CRITICAL: Track all unauthorized access attempts.
        QUAN TRỌNG BẢOMẬT: Theo dõi tất cả các nỗ lực truy cập trái phép.

        Args:
            actor: Actor denied access / Tác nhân bị từ chối truy cập
            role: Role of actor / Vai trò của tác nhân
            action: Action denied / Hành động bị từ chối
            procedure_id: Affected procedure (if applicable) / ID thủ tục bị ảnh hưởng
            procedure_code: Procedure type (if applicable) / Mã loại thủ tục
            reason: Reason for denial / Lý do từ chối
        """
        event = AuditEvent(
            event_type=AuditEventType.PERMISSION_DENIED,
            actor=actor,
            role=role,
            action=action,
            procedure_id=procedure_id,
            procedure_code=procedure_code,
            details={"reason": reason or "Unauthorized"}
        )
        self.logger.warning(event.to_json())

    def log_validation_failed(
        self,
        actor: ActorType,
        role: Role,
        action: Action,
        procedure_code: Optional[str] = None,
        errors: Optional[list] = None
    ) -> None:
        """
        Log validation failure event.
        Ghi âm sự kiện thất bại xác thực.

        Args:
            actor: Actor submitting invalid data / Tác nhân gửi dữ liệu không hợp lệ
            role: Role of actor / Vai trò của tác nhân
            action: Action attempted / Hành động được cố gắng
            procedure_code: Procedure type (if applicable) / Mã loại thủ tục
            errors: List of validation errors / Danh sách các lỗi xác thực
        """
        event = AuditEvent(
            event_type=AuditEventType.VALIDATION_FAILED,
            actor=actor,
            role=role,
            action=action,
            procedure_code=procedure_code,
            details={
                "validation_errors": [
                    f"{e.field}: {e.message}" if hasattr(e, 'field') else str(e)
                    for e in (errors or [])
                ]
            }
        )
        self.logger.warning(event.to_json())

    def log_duplicate_request_rejected(
        self,
        request_id: UUID,
        procedure_code: str
    ) -> None:
        """
        Log duplicate request rejection event.
        Ghi âm sự kiện từ chối yêu cầu trùng lặp.

        IDEMPOTENCY CRITICAL: Track all duplicate requests for idempotency guarantees.
        QUAN TRỌNG IDEMPOTENCY: Theo dõi tất cả các yêu cầu trùng lặp để đảm bảo idempotency.

        Args:
            request_id: Duplicate request ID / ID yêu cầu trùng lặp
            procedure_code: Procedure type / Mã loại thủ tục
        """
        event = AuditEvent(
            event_type=AuditEventType.DUPLICATE_REQUEST_REJECTED,
            actor=ActorType.SYSTEM,
            role=Role.ADMIN,  # System-level event
            action=Action.CREATE,
            procedure_code=procedure_code,
            details={
                "duplicate_request_id": str(request_id),
                "reason": "Idempotency enforcement"
            }
        )
        self.logger.info(event.to_json())

    def log_error_occurred(
        self,
        actor: ActorType,
        role: Role,
        action: Action,
        error_message: str,
        procedure_code: Optional[str] = None,
        procedure_id: Optional[UUID] = None
    ) -> None:
        """
        Log error event.
        Ghi âm sự kiện lỗi.

        Args:
            actor: Actor when error occurred / Tác nhân khi lỗi xảy ra
            role: Role of actor / Vai trò của tác nhân
            action: Action being attempted / Hành động được cố gắng
            error_message: Error details (no PII) / Chi tiết lỗi (không có PII)
            procedure_code: Procedure type (if applicable) / Mã loại thủ tục
            procedure_id: Procedure ID (if applicable) / ID thủ tục
        """
        event = AuditEvent(
            event_type=AuditEventType.ERROR_OCCURRED,
            actor=actor,
            role=role,
            action=action,
            procedure_code=procedure_code,
            procedure_id=procedure_id,
            error_message=error_message
        )
        self.logger.error(event.to_json())

    def log_review_task_created(
        self,
        role: Role,
        procedure_id: UUID,
        procedure_code: str,
        sla_due_at: datetime,
    ) -> None:
        """
        Log creation of a HITL review task (append-only).
        Ghi âm việc tạo nhiệm vụ rà soát HITL (chỉ thêm).
        """
        event = AuditEvent(
            event_type=AuditEventType.REVIEW_TASK_CREATED,
            actor=ActorType.HUMAN,
            role=role,
            action=Action.REVIEW,
            procedure_id=procedure_id,
            procedure_code=procedure_code,
            details={"sla_due_at": sla_due_at.isoformat()},
        )
        self.logger.info(event.to_json())

    def log_review_decision(
        self,
        role: Role,
        procedure_id: UUID,
        procedure_code: str,
        decision: str,
        reason: str,
    ) -> None:
        """
        Log final human decision with mandatory reason (append-only).
        Ghi âm quyết định cuối cùng của con người với lý do bắt buộc (chỉ thêm).
        """
        event = AuditEvent(
            event_type=AuditEventType.REVIEW_DECISION_RECORDED,
            actor=ActorType.HUMAN,
            role=role,
            action=Action.REVIEW,
            procedure_id=procedure_id,
            procedure_code=procedure_code,
            details={"decision": decision, "reason": reason},
        )
        self.logger.info(event.to_json())

    @staticmethod
    def _map_status_to_action(state_before: str, state_after: str) -> Action:
        """
        Map status transition to corresponding action.
        Ánh xạ chuyển đổi trạng thái thành hành động tương ứng.

        Args:
            state_before: Previous status / Trạng thái trước đó
            state_after: New status / Trạng thái mới

        Returns:
            Corresponding action / Hành động tương ứng
        """
        if state_after == "PENDING_REVIEW":
            return Action.SUBMIT
        elif state_after == "ESCALATED":
            return Action.ESCALATE
        elif state_after == "APPROVED":
            return Action.APPROVE
        elif state_after == "REJECTED":
            return Action.REJECT
        elif state_after in ["SUBMITTED_TO_BRO"]:
            return Action.REVIEW
        else:
            return Action.UPDATE


# ============================================================================
# SINGLETON INSTANCE
# INSTANCE SINGLETON
# ============================================================================

# Global audit logger instance for use throughout the application
# Instance hệ thống ghi âm kiểm toán toàn cầu để sử dụng trên toàn ứng dụng
audit_logger = AuditLogger()