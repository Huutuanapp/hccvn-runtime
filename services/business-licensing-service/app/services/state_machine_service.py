# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/state_machine_service.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): enum, typing
# Imports (VI): enum, typing
# Functions (EN): none
# Functions (VI): none
# Classes (EN): ProcedureStatus, ActorType, StateMachineService
# Classes (VI): ProcedureStatus, ActorType, StateMachineService
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File: services/business-licensing-service/app/services/state_machine_service.py
# PHASE 6 – SERVICE LAYER (BUSINESS RULES)
# BUSINESS LOGIC ONLY – IMPLEMENTS STATE MACHINE FROM GOVERNANCE DOCS

"""
State Machine Service
Dịch vụ máy trạng thái

Implements procedure state machine based on docs/PROCEDURE_STATE_MACHINE.md.
Triển khai máy trạng thái thủ tục dựa trên docs/PROCEDURE_STATE_MACHINE.md.

Defines canonical status values, allowed transitions, and actor permissions.
Defines canonical status values, allowed transitions, and actor permissions.
Xác định các giá trị trạng thái chính tắc, chuyển đổi được phép và quyền tác nhân.

Reference: docs/PROCEDURE_STATE_MACHINE.md
Tham khảo: docs/PROCEDURE_STATE_MACHINE.md
"""

from enum import Enum
from typing import Dict, Set, Tuple, Optional


class ProcedureStatus(str, Enum):
    """
    Canonical procedure status values (locked).
    Các giá trị trạng thái thủ tục chính tắc (đã khóa).
    """
    DRAFT = "DRAFT"
    PENDING_REVIEW = "PENDING_REVIEW"
    ESCALATED = "ESCALATED"
    SUBMITTED_TO_BRO = "SUBMITTED_TO_BRO"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class ActorType(str, Enum):
    """
    Actor types for state transitions.
    Các loại tác nhân cho chuyển đổi trạng thái.
    """
    AI = "AI"
    HUMAN = "HUMAN"
    SYSTEM = "SYSTEM"


class StateMachineService:
    """
    State machine service for procedure status transitions.
    Dịch vụ máy trạng thái cho chuyển đổi trạng thái thủ tục.

    Enforces allowed transitions, actor permissions, and business rules
    based on governance documentation.
    Thực thi các chuyển đổi được phép, quyền tác nhân và quy tắc nghiệp vụ
    dựa trên tài liệu quản trị.
    """

    # Allowed transitions: (from_status, to_status) -> Set[ActorType]
    # Các chuyển đổi được phép: (từ_trạng_thái, đến_trạng_thái) -> Tập[LoạiTácNhân]
    ALLOWED_TRANSITIONS: Dict[Tuple[str, str], Set[ActorType]] = {
        # DRAFT transitions
        (ProcedureStatus.DRAFT, ProcedureStatus.DRAFT): {ActorType.AI, ActorType.HUMAN},
        (ProcedureStatus.DRAFT, ProcedureStatus.PENDING_REVIEW): {ActorType.AI},
        (ProcedureStatus.DRAFT, ProcedureStatus.ESCALATED): {ActorType.AI, ActorType.HUMAN},

        # PENDING_REVIEW transitions
        (ProcedureStatus.PENDING_REVIEW, ProcedureStatus.DRAFT): {ActorType.HUMAN},
        (ProcedureStatus.PENDING_REVIEW, ProcedureStatus.ESCALATED): {ActorType.HUMAN},
        (ProcedureStatus.PENDING_REVIEW, ProcedureStatus.SUBMITTED_TO_BRO): {ActorType.AI},

        # ESCALATED transitions
        (ProcedureStatus.ESCALATED, ProcedureStatus.DRAFT): {ActorType.HUMAN},
        (ProcedureStatus.ESCALATED, ProcedureStatus.PENDING_REVIEW): {ActorType.HUMAN},

        # SUBMITTED_TO_BRO transitions
        (ProcedureStatus.SUBMITTED_TO_BRO, ProcedureStatus.APPROVED): {ActorType.AI},
        (ProcedureStatus.SUBMITTED_TO_BRO, ProcedureStatus.REJECTED): {ActorType.AI},

        # Terminal state confirmations
        (ProcedureStatus.APPROVED, ProcedureStatus.APPROVED): {ActorType.HUMAN},
        (ProcedureStatus.REJECTED, ProcedureStatus.REJECTED): {ActorType.HUMAN},
        (ProcedureStatus.REJECTED, ProcedureStatus.DRAFT): {ActorType.HUMAN},
    }

    def __init__(self):
        """Initialize state machine service."""
        pass

    def is_transition_allowed(
        self,
        from_status: str,
        to_status: str,
        actor: ActorType
    ) -> bool:
        """
        Check if status transition is allowed for given actor.
        Kiểm tra xem chuyển đổi trạng thái có được phép cho tác nhân đã cho không.

        Args:
            from_status: Current status / Trạng thái hiện tại
            to_status: Target status / Trạng thái đích
            actor: Actor performing transition / Tác nhân thực hiện chuyển đổi

        Returns:
            bool: True if transition is allowed / True nếu chuyển đổi được phép
        """
        transition_key = (from_status, to_status)

        if transition_key not in self.ALLOWED_TRANSITIONS:
            return False

        allowed_actors = self.ALLOWED_TRANSITIONS[transition_key]
        return actor in allowed_actors

    def get_allowed_transitions(self, from_status: str) -> Dict[str, Set[ActorType]]:
        """
        Get all allowed transitions from current status.
        Lấy tất cả các chuyển đổi được phép từ trạng thái hiện tại.

        Args:
            from_status: Current status / Trạng thái hiện tại

        Returns:
            Dict mapping target status to allowed actors
            Dict ánh xạ trạng thái đích đến các tác nhân được phép
        """
        result = {}
        for (from_state, to_state), actors in self.ALLOWED_TRANSITIONS.items():
            if from_state == from_status:
                result[to_state] = actors
        return result

    def validate_transition(
        self,
        from_status: str,
        to_status: str,
        actor: ActorType
    ) -> Tuple[bool, Optional[str]]:
        """
        Validate state transition with detailed error message.
        Xác thực chuyển đổi trạng thái với thông báo lỗi chi tiết.

        Args:
            from_status: Current status / Trạng thái hiện tại
            to_status: Target status / Trạng thái đích
            actor: Actor performing transition / Tác nhân thực hiện chuyển đổi

        Returns:
            Tuple of (is_valid, error_message)
            Tuple của (hợp_lệ, thông_báo_lỗi)
        """
        # Check if statuses are valid
        try:
            ProcedureStatus(from_status)
            ProcedureStatus(to_status)
        except ValueError as e:
            return False, f"Invalid status value: {str(e)}"

        # Check if transition exists
        transition_key = (from_status, to_status)
        if transition_key not in self.ALLOWED_TRANSITIONS:
            return False, f"Transition from {from_status} to {to_status} is not allowed"

        # Check if actor has permission
        allowed_actors = self.ALLOWED_TRANSITIONS[transition_key]
        if actor not in allowed_actors:
            return False, f"Actor {actor} cannot perform transition from {from_status} to {to_status}"

        return True, None

    def is_terminal_status(self, status: str) -> bool:
        """
        Check if status is a terminal (final) state.
        Kiểm tra xem trạng thái có phải là trạng thái cuối cùng không.

        Args:
            status: Status to check / Trạng thái cần kiểm tra

        Returns:
            bool: True if terminal status / True nếu là trạng thái cuối cùng
        """
        terminal_statuses = {ProcedureStatus.APPROVED, ProcedureStatus.REJECTED}
        return status in terminal_statuses

    def get_initial_status(self) -> str:
        """
        Get initial status for new procedures.
        Lấy trạng thái ban đầu cho các thủ tục mới.

        Returns:
            str: Initial status value / Giá trị trạng thái ban đầu
        """
        return ProcedureStatus.DRAFT

    def requires_human_decision(self, from_status: str, to_status: str) -> bool:
        """
        Check if transition requires explicit human decision.
        Kiểm tra xem chuyển đổi có yêu cầu quyết định rõ ràng từ con người không.

        Args:
            from_status: Current status / Trạng thái hiện tại
            to_status: Target status / Trạng thái đích

        Returns:
            bool: True if human decision required / True nếu yêu cầu quyết định từ con người
        """
        human_only_transitions = {
            (ProcedureStatus.PENDING_REVIEW, ProcedureStatus.ESCALATED),
            (ProcedureStatus.ESCALATED, ProcedureStatus.DRAFT),
            (ProcedureStatus.ESCALATED, ProcedureStatus.PENDING_REVIEW),
            (ProcedureStatus.REJECTED, ProcedureStatus.DRAFT),
            (ProcedureStatus.APPROVED, ProcedureStatus.APPROVED),
            (ProcedureStatus.REJECTED, ProcedureStatus.REJECTED),
        }
        return (from_status, to_status) in human_only_transitions