# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/workflows/state_machine.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): enum, typing, dataclasses
# Imports (VI): enum, typing, dataclasses
# Functions (EN): none
# Functions (VI): none
# Classes (EN): BusinessState, ValidationResult, StateMachine
# Classes (VI): BusinessState, ValidationResult, StateMachine
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/services/workflows/state_machine.py
Purpose: Business lifecycle state machine per Decree 168/2025/ND-CP
EN: State machine for business registration lifecycle with transition validation
VI: Máy trạng thái cho vòng đời đăng ký kinh doanh với xác thực chuyển đổi

PHASE 4 - ORCHESTRATION:
- Implements business state transitions per Decree 168/2025
- Validates allowed state transitions
- Prevents invalid business state changes
"""

from enum import Enum
from typing import List, Optional, Dict
from dataclasses import dataclass


class BusinessState(str, Enum):
    """
    Business lifecycle states per Decree 168/2025/ND-CP Articles 27-40.
    
    EN: States represent the current status of a business registration.
    VI: Các trạng thái đại diện cho tình trạng hiện tại của đăng ký kinh doanh.
    """
    
    # Initial state
    NOT_REGISTERED = "NOT_REGISTERED"  # Initial: No registration submitted
    
    # Registration states (UC-01)
    PENDING_REVIEW = "PENDING_REVIEW"  # Registration submitted, awaiting DPI review
    REGISTERED = "REGISTERED"  # Active business, operations allowed
    REJECTED = "REJECTED"  # Registration/amendment rejected by DPI
    
    # Amendment states (UC-02)
    AMENDING = "AMENDING"  # Amendment in progress
    
    # Suspension states (UC-03)
    SUSPENDED = "SUSPENDED"  # Temporarily suspended
    
    # Authorization states (UC-04)
    AUTHORIZED = "AUTHORIZED"  # Representative authorized
    
    # Termination states (UC-03)
    TERMINATING = "TERMINATING"  # Dissolution in progress
    TERMINATED = "TERMINATED"  # Business dissolved (final state)


@dataclass
class ValidationResult:
    """Result of state transition validation"""
    is_valid: bool
    error: Optional[str] = None
    allowed_transitions: Optional[List[BusinessState]] = None


class StateMachine:
    """
    Business lifecycle state machine.
    
    Validates state transitions per Decree 168/2025/ND-CP.
    Enforces business rules for state changes.
    
    Usage:
        result = StateMachine.validate_transition(
            BusinessState.NOT_REGISTERED,
            BusinessState.PENDING_REVIEW
        )
        if result.is_valid:
            # Proceed with transition
            pass
    """
    
    # Allowed state transitions per Decree 168/2025
    # Format: {from_state: [allowed_to_states]}
    TRANSITIONS: Dict[BusinessState, List[BusinessState]] = {
        # Initial → Registration
        BusinessState.NOT_REGISTERED: [
            BusinessState.PENDING_REVIEW,  # UC-01: Submit registration
        ],
        
        # Registration review → Approved or Rejected
        BusinessState.PENDING_REVIEW: [
            BusinessState.REGISTERED,  # DPI approves registration
            BusinessState.REJECTED,  # DPI rejects registration
        ],
        
        # Active business → Various operations
        BusinessState.REGISTERED: [
            BusinessState.AMENDING,  # UC-02: Submit amendment
            BusinessState.SUSPENDED,  # UC-03: Temporary suspension
            BusinessState.TERMINATING,  # UC-03: Begin dissolution
            BusinessState.AUTHORIZED,  # UC-04: Authorize representative
        ],
        
        # Amendment → Back to registered or rejected
        BusinessState.AMENDING: [
            BusinessState.REGISTERED,  # Amendment approved/completed
            BusinessState.REJECTED,  # Amendment rejected
        ],
        
        # Suspended → Resume or terminate
        BusinessState.SUSPENDED: [
            BusinessState.REGISTERED,  # Resume operations
            BusinessState.TERMINATED,  # Direct termination from suspension
        ],
        
        # Authorized → Active operations or reject (Phase 4D-3.2) / Đã ủy quyền → Hoạt động hoặc từ chối
        BusinessState.AUTHORIZED: [
            BusinessState.REGISTERED,  # Revoke authorization / Thu hồi ủy quyền
            BusinessState.REJECTED,  # Authorization rejected / Ủy quyền bị từ chối
        ],
        
        # Terminating → Final or cancel
        BusinessState.TERMINATING: [
            BusinessState.TERMINATED,  # Complete dissolution
            BusinessState.REGISTERED,  # Cancel dissolution
        ],
        
        # Terminal state (no transitions allowed)
        BusinessState.TERMINATED: [],
        
        # Rejected → Restart process
        BusinessState.REJECTED: [
            BusinessState.NOT_REGISTERED,  # Restart registration process
        ],
    }
    
    @classmethod
    def can_transition(cls, from_state: BusinessState, to_state: BusinessState) -> bool:
        """
        Check if state transition is allowed.
        
        Args:
            from_state: Current business state
            to_state: Target business state
        
        Returns:
            True if transition is allowed, False otherwise
        
        Example:
            >>> StateMachine.can_transition(
            ...     BusinessState.NOT_REGISTERED,
            ...     BusinessState.PENDING_REVIEW
            ... )
            True
        """
        allowed_states = cls.TRANSITIONS.get(from_state, [])
        return to_state in allowed_states
    
    @classmethod
    def validate_transition(
        cls,
        from_state: BusinessState,
        to_state: BusinessState
    ) -> ValidationResult:
        """
        Validate state transition with detailed result.
        
        Args:
            from_state: Current business state
            to_state: Target business state
        
        Returns:
            ValidationResult with is_valid flag and error message if invalid
        
        Example:
            >>> result = StateMachine.validate_transition(
            ...     BusinessState.REGISTERED,
            ...     BusinessState.TERMINATED
            ... )
            >>> result.is_valid
            False
            >>> result.error
            'Invalid state transition: REGISTERED → TERMINATED. Must go through TERMINATING first.'
        """
        if cls.can_transition(from_state, to_state):
            return ValidationResult(is_valid=True)
        
        allowed = cls.get_allowed_transitions(from_state)
        allowed_names = [state.value for state in allowed]
        
        error_message = (
            f"Invalid state transition: {from_state.value} → {to_state.value}. "
            f"Allowed transitions: {', '.join(allowed_names) if allowed_names else 'none (terminal state)'}"
        )
        
        return ValidationResult(
            is_valid=False,
            error=error_message,
            allowed_transitions=allowed
        )
    
    @classmethod
    def get_allowed_transitions(cls, from_state: BusinessState) -> List[BusinessState]:
        """
        Get list of allowed next states from current state.
        
        Args:
            from_state: Current business state
        
        Returns:
            List of BusinessState values that are valid transitions
        
        Example:
            >>> StateMachine.get_allowed_transitions(BusinessState.REGISTERED)
            [BusinessState.AMENDING, BusinessState.SUSPENDED, BusinessState.TERMINATING, BusinessState.AUTHORIZED]
        """
        return cls.TRANSITIONS.get(from_state, [])
    
    @classmethod
    def is_terminal_state(cls, state: BusinessState) -> bool:
        """
        Check if state is terminal (no transitions allowed).
        
        Args:
            state: Business state to check
        
        Returns:
            True if state is terminal (TERMINATED), False otherwise
        
        Example:
            >>> StateMachine.is_terminal_state(BusinessState.TERMINATED)
            True
            >>> StateMachine.is_terminal_state(BusinessState.REGISTERED)
            False
        """
        return len(cls.TRANSITIONS.get(state, [])) == 0
    
    @classmethod
    def get_state_description(cls, state: BusinessState) -> str:
        """
        Get human-readable description of state.
        
        Args:
            state: Business state
        
        Returns:
            English description of the state
        """
        descriptions = {
            BusinessState.NOT_REGISTERED: "Initial state, no registration submitted",
            BusinessState.PENDING_REVIEW: "Registration submitted, awaiting DPI review within 3 business days",
            BusinessState.REGISTERED: "Active business, operations allowed",
            BusinessState.REJECTED: "Registration/amendment rejected by DPI",
            BusinessState.AMENDING: "Amendment in progress, awaiting review",
            BusinessState.SUSPENDED: "Temporarily suspended, operations not allowed",
            BusinessState.AUTHORIZED: "Representative authorized with defined scope",
            BusinessState.TERMINATING: "Dissolution in progress, obligations being cleared",
            BusinessState.TERMINATED: "Business dissolved, registration archived (final state)",
        }
        return descriptions.get(state, f"Unknown state: {state.value}")
