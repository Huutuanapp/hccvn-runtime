# ============================================
# File: hccvn-runtime/services/business-licensing-service/tests/test_state_machine.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pytest, app.services.workflows.state_machine
# Imports (VI): pytest, app.services.workflows.state_machine
# Functions (EN): none
# Functions (VI): none
# Classes (EN): TestBusinessStateTransitions, TestInvalidStateTransitions, TestCanTransition, TestGetAllowedTransitions, TestTerminalState, TestStateDescriptions, TestValidationResult
# Classes (VI): TestBusinessStateTransitions, TestInvalidStateTransitions, TestCanTransition, TestGetAllowedTransitions, TestTerminalState, TestStateDescriptions, TestValidationResult
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/tests/test_state_machine.py
Purpose: Unit tests for business state machine
EN: Validates state transitions per Decree 168/2025
VI: Xác thực chuyển đổi trạng thái theo Nghị định 168/2025

PHASE 4 - ORCHESTRATION TESTS:
- Valid state transition tests
- Invalid state transition tests
- Terminal state tests
- State description tests
"""

import pytest
from app.services.workflows.state_machine import BusinessState, StateMachine, ValidationResult


class TestBusinessStateTransitions:
    """Test valid state transitions"""
    
    def test_not_registered_to_pending_review(self):
        """UC-01: Submit registration from initial state"""
        result = StateMachine.validate_transition(
            BusinessState.NOT_REGISTERED,
            BusinessState.PENDING_REVIEW
        )
        assert result.is_valid is True
        assert result.error is None
    
    def test_pending_review_to_registered(self):
        """DPI approves registration"""
        result = StateMachine.validate_transition(
            BusinessState.PENDING_REVIEW,
            BusinessState.REGISTERED
        )
        assert result.is_valid is True
    
    def test_pending_review_to_rejected(self):
        """DPI rejects registration"""
        result = StateMachine.validate_transition(
            BusinessState.PENDING_REVIEW,
            BusinessState.REJECTED
        )
        assert result.is_valid is True
    
    def test_registered_to_amending(self):
        """UC-02: Start amendment process"""
        result = StateMachine.validate_transition(
            BusinessState.REGISTERED,
            BusinessState.AMENDING
        )
        assert result.is_valid is True
    
    def test_registered_to_suspended(self):
        """UC-03: Suspend business operations"""
        result = StateMachine.validate_transition(
            BusinessState.REGISTERED,
            BusinessState.SUSPENDED
        )
        assert result.is_valid is True
    
    def test_registered_to_terminating(self):
        """UC-03: Begin dissolution process"""
        result = StateMachine.validate_transition(
            BusinessState.REGISTERED,
            BusinessState.TERMINATING
        )
        assert result.is_valid is True
    
    def test_registered_to_authorized(self):
        """UC-04: Authorize representative"""
        result = StateMachine.validate_transition(
            BusinessState.REGISTERED,
            BusinessState.AUTHORIZED
        )
        assert result.is_valid is True
    
    def test_amending_to_registered(self):
        """Amendment approved, return to registered"""
        result = StateMachine.validate_transition(
            BusinessState.AMENDING,
            BusinessState.REGISTERED
        )
        assert result.is_valid is True
    
    def test_amending_to_rejected(self):
        """Amendment rejected by DPI"""
        result = StateMachine.validate_transition(
            BusinessState.AMENDING,
            BusinessState.REJECTED
        )
        assert result.is_valid is True
    
    def test_suspended_to_registered(self):
        """Resume operations from suspension"""
        result = StateMachine.validate_transition(
            BusinessState.SUSPENDED,
            BusinessState.REGISTERED
        )
        assert result.is_valid is True
    
    def test_suspended_to_terminated(self):
        """Direct termination from suspended state"""
        result = StateMachine.validate_transition(
            BusinessState.SUSPENDED,
            BusinessState.TERMINATED
        )
        assert result.is_valid is True
    
    def test_authorized_to_registered(self):
        """Revoke authorization"""
        result = StateMachine.validate_transition(
            BusinessState.AUTHORIZED,
            BusinessState.REGISTERED
        )
        assert result.is_valid is True
    
    def test_terminating_to_terminated(self):
        """Complete dissolution process"""
        result = StateMachine.validate_transition(
            BusinessState.TERMINATING,
            BusinessState.TERMINATED
        )
        assert result.is_valid is True
    
    def test_terminating_to_registered(self):
        """Cancel dissolution, resume operations"""
        result = StateMachine.validate_transition(
            BusinessState.TERMINATING,
            BusinessState.REGISTERED
        )
        assert result.is_valid is True
    
    def test_rejected_to_not_registered(self):
        """Restart registration after rejection"""
        result = StateMachine.validate_transition(
            BusinessState.REJECTED,
            BusinessState.NOT_REGISTERED
        )
        assert result.is_valid is True


class TestInvalidStateTransitions:
    """Test invalid state transitions"""
    
    def test_not_registered_to_registered(self):
        """Cannot skip PENDING_REVIEW"""
        result = StateMachine.validate_transition(
            BusinessState.NOT_REGISTERED,
            BusinessState.REGISTERED
        )
        assert result.is_valid is False
        assert result.error is not None
        assert "PENDING_REVIEW" in result.error
    
    def test_registered_to_terminated(self):
        """Must go through TERMINATING first"""
        result = StateMachine.validate_transition(
            BusinessState.REGISTERED,
            BusinessState.TERMINATED
        )
        assert result.is_valid is False
        assert result.error is not None
        assert "TERMINATING" in result.error or "AMENDING" in result.error
    
    def test_pending_review_to_amending(self):
        """Cannot amend before registration approved"""
        result = StateMachine.validate_transition(
            BusinessState.PENDING_REVIEW,
            BusinessState.AMENDING
        )
        assert result.is_valid is False
    
    def test_amending_to_suspended(self):
        """Cannot suspend while amending"""
        result = StateMachine.validate_transition(
            BusinessState.AMENDING,
            BusinessState.SUSPENDED
        )
        assert result.is_valid is False
    
    def test_terminated_to_any_state(self):
        """Terminal state - no transitions allowed"""
        for state in BusinessState:
            if state == BusinessState.TERMINATED:
                continue
            result = StateMachine.validate_transition(
                BusinessState.TERMINATED,
                state
            )
            assert result.is_valid is False, f"Should not allow TERMINATED → {state.value}"


class TestCanTransition:
    """Test can_transition() method"""
    
    def test_can_transition_valid(self):
        """Test valid transition returns True"""
        assert StateMachine.can_transition(
            BusinessState.NOT_REGISTERED,
            BusinessState.PENDING_REVIEW
        ) is True
    
    def test_can_transition_invalid(self):
        """Test invalid transition returns False"""
        assert StateMachine.can_transition(
            BusinessState.NOT_REGISTERED,
            BusinessState.REGISTERED
        ) is False
    
    def test_can_transition_terminal_state(self):
        """Test terminal state returns False for any transition"""
        assert StateMachine.can_transition(
            BusinessState.TERMINATED,
            BusinessState.REGISTERED
        ) is False


class TestGetAllowedTransitions:
    """Test get_allowed_transitions() method"""
    
    def test_not_registered_allowed_transitions(self):
        """NOT_REGISTERED should only allow PENDING_REVIEW"""
        allowed = StateMachine.get_allowed_transitions(BusinessState.NOT_REGISTERED)
        assert len(allowed) == 1
        assert BusinessState.PENDING_REVIEW in allowed
    
    def test_pending_review_allowed_transitions(self):
        """PENDING_REVIEW should allow REGISTERED or REJECTED"""
        allowed = StateMachine.get_allowed_transitions(BusinessState.PENDING_REVIEW)
        assert len(allowed) == 2
        assert BusinessState.REGISTERED in allowed
        assert BusinessState.REJECTED in allowed
    
    def test_registered_allowed_transitions(self):
        """REGISTERED should allow multiple operational transitions"""
        allowed = StateMachine.get_allowed_transitions(BusinessState.REGISTERED)
        assert len(allowed) == 4
        assert BusinessState.AMENDING in allowed
        assert BusinessState.SUSPENDED in allowed
        assert BusinessState.TERMINATING in allowed
        assert BusinessState.AUTHORIZED in allowed
    
    def test_terminated_allowed_transitions(self):
        """TERMINATED should allow no transitions"""
        allowed = StateMachine.get_allowed_transitions(BusinessState.TERMINATED)
        assert len(allowed) == 0


class TestTerminalState:
    """Test terminal state detection"""
    
    def test_terminated_is_terminal(self):
        """TERMINATED state is terminal"""
        assert StateMachine.is_terminal_state(BusinessState.TERMINATED) is True
    
    def test_non_terminal_states(self):
        """All other states are not terminal"""
        for state in BusinessState:
            if state == BusinessState.TERMINATED:
                continue
            assert StateMachine.is_terminal_state(state) is False


class TestStateDescriptions:
    """Test state description retrieval"""
    
    def test_all_states_have_descriptions(self):
        """Every state should have a description"""
        for state in BusinessState:
            description = StateMachine.get_state_description(state)
            assert description is not None
            assert len(description) > 0
            assert "Unknown state" not in description
    
    def test_not_registered_description(self):
        """NOT_REGISTERED description is accurate"""
        description = StateMachine.get_state_description(BusinessState.NOT_REGISTERED)
        assert "Initial state" in description
    
    def test_pending_review_description(self):
        """PENDING_REVIEW description mentions review period"""
        description = StateMachine.get_state_description(BusinessState.PENDING_REVIEW)
        assert "3 business days" in description
    
    def test_terminated_description(self):
        """TERMINATED description indicates final state"""
        description = StateMachine.get_state_description(BusinessState.TERMINATED)
        assert "final state" in description.lower()


class TestValidationResult:
    """Test ValidationResult structure"""
    
    def test_valid_result_structure(self):
        """Valid result has correct structure"""
        result = StateMachine.validate_transition(
            BusinessState.NOT_REGISTERED,
            BusinessState.PENDING_REVIEW
        )
        assert isinstance(result, ValidationResult)
        assert result.is_valid is True
        assert result.error is None
    
    def test_invalid_result_structure(self):
        """Invalid result has error message"""
        result = StateMachine.validate_transition(
            BusinessState.NOT_REGISTERED,
            BusinessState.REGISTERED
        )
        assert isinstance(result, ValidationResult)
        assert result.is_valid is False
        assert result.error is not None
        assert len(result.error) > 0
    
    def test_invalid_result_includes_allowed_transitions(self):
        """Invalid result shows allowed transitions"""
        result = StateMachine.validate_transition(
            BusinessState.NOT_REGISTERED,
            BusinessState.REGISTERED
        )
        assert result.allowed_transitions is not None
        assert len(result.allowed_transitions) > 0
        assert BusinessState.PENDING_REVIEW in result.allowed_transitions


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
