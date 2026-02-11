# ============================================
# File: hccvn-runtime/services/business-licensing-service/tests/test_confidence_policy.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pytest, app.services.ai.confidence_policy
# Imports (VI): pytest, app.services.ai.confidence_policy
# Functions (EN): none
# Functions (VI): none
# Classes (EN): TestDecisionAction, TestConfidenceThresholds, TestActionPolicy, TestConfidencePolicyService, TestGlobalConfidencePolicy, TestConfidencePolicyIntegration
# Classes (VI): TestDecisionAction, TestConfidenceThresholds, TestActionPolicy, TestConfidencePolicyService, TestGlobalConfidencePolicy, TestConfidencePolicyIntegration
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: tests/test_confidence_policy.py
Purpose: Comprehensive tests for confidence-based action policy
EN: Tests for DecisionAction, ConfidenceThresholds, and ConfidencePolicyService
VI: Các bài kiểm tra cho chính sách hành động dựa trên tin cậy

Test Coverage:
- DecisionAction enum values
- Confidence threshold bands (HIGH/MEDIUM/LOW)
- Action determination from confidence scores
- ActionPolicy resolution with reasoning and guidance
- Threshold configuration and validation
- Edge cases and boundary conditions
"""

import pytest
from app.services.ai.confidence_policy import (
    DecisionAction,
    ConfidenceThresholds,
    ActionPolicy,
    ConfidencePolicyService,
    get_confidence_policy,
    reset_confidence_policy,
)


# ============================================================================
# DECISION ACTION TESTS
# ============================================================================

class TestDecisionAction:
    """Tests for DecisionAction enum"""
    
    def test_decision_action_values(self):
        """Test that DecisionAction has expected values"""
        assert hasattr(DecisionAction, "AUTO")
        assert hasattr(DecisionAction, "WARN")
        assert hasattr(DecisionAction, "ESCALATE")
        assert len(DecisionAction) == 3
    
    def test_decision_action_string_values(self):
        """Test DecisionAction string values"""
        assert DecisionAction.AUTO.value == "AUTO"
        assert DecisionAction.WARN.value == "WARN"
        assert DecisionAction.ESCALATE.value == "ESCALATE"


# ============================================================================
# CONFIDENCE THRESHOLDS TESTS
# ============================================================================

class TestConfidenceThresholds:
    """Tests for confidence threshold configuration"""
    
    def test_threshold_values(self):
        """Test default threshold values"""
        assert ConfidenceThresholds.HIGH_THRESHOLD == 0.90
        assert ConfidenceThresholds.MEDIUM_THRESHOLD == 0.70
    
    def test_get_action_high_confidence(self):
        """Test action for high confidence scores (>= 0.90)"""
        assert ConfidenceThresholds.get_action(1.0) == DecisionAction.AUTO
        assert ConfidenceThresholds.get_action(0.99) == DecisionAction.AUTO
        assert ConfidenceThresholds.get_action(0.95) == DecisionAction.AUTO
        assert ConfidenceThresholds.get_action(0.90) == DecisionAction.AUTO
    
    def test_get_action_medium_confidence(self):
        """Test action for medium confidence scores (0.70 - 0.89)"""
        assert ConfidenceThresholds.get_action(0.89) == DecisionAction.WARN
        assert ConfidenceThresholds.get_action(0.85) == DecisionAction.WARN
        assert ConfidenceThresholds.get_action(0.80) == DecisionAction.WARN
        assert ConfidenceThresholds.get_action(0.75) == DecisionAction.WARN
        assert ConfidenceThresholds.get_action(0.70) == DecisionAction.WARN
    
    def test_get_action_low_confidence(self):
        """Test action for low confidence scores (< 0.70)"""
        assert ConfidenceThresholds.get_action(0.69) == DecisionAction.ESCALATE
        assert ConfidenceThresholds.get_action(0.65) == DecisionAction.ESCALATE
        assert ConfidenceThresholds.get_action(0.50) == DecisionAction.ESCALATE
        assert ConfidenceThresholds.get_action(0.30) == DecisionAction.ESCALATE
        assert ConfidenceThresholds.get_action(0.10) == DecisionAction.ESCALATE
        assert ConfidenceThresholds.get_action(0.0) == DecisionAction.ESCALATE
    
    def test_is_auto_processable(self):
        """Test auto-processable check"""
        assert ConfidenceThresholds.is_auto_processable(0.95) is True
        assert ConfidenceThresholds.is_auto_processable(0.90) is True
        assert ConfidenceThresholds.is_auto_processable(0.89) is False
        assert ConfidenceThresholds.is_auto_processable(0.70) is False
        assert ConfidenceThresholds.is_auto_processable(0.50) is False
    
    def test_requires_manual_review(self):
        """Test manual review requirement check"""
        assert ConfidenceThresholds.requires_manual_review(0.95) is False
        assert ConfidenceThresholds.requires_manual_review(0.90) is False
        assert ConfidenceThresholds.requires_manual_review(0.89) is False
        assert ConfidenceThresholds.requires_manual_review(0.70) is False
        assert ConfidenceThresholds.requires_manual_review(0.69) is True
        assert ConfidenceThresholds.requires_manual_review(0.50) is True
    
    def test_get_confidence_band(self):
        """Test confidence band naming"""
        assert ConfidenceThresholds.get_confidence_band(0.95) == "HIGH"
        assert ConfidenceThresholds.get_confidence_band(0.90) == "HIGH"
        assert ConfidenceThresholds.get_confidence_band(0.85) == "MEDIUM"
        assert ConfidenceThresholds.get_confidence_band(0.70) == "MEDIUM"
        assert ConfidenceThresholds.get_confidence_band(0.65) == "LOW"
        assert ConfidenceThresholds.get_confidence_band(0.50) == "LOW"


# ============================================================================
# ACTION POLICY TESTS
# ============================================================================

class TestActionPolicy:
    """Tests for ActionPolicy dataclass"""
    
    def test_action_policy_creation(self):
        """Test creating ActionPolicy instance"""
        policy = ActionPolicy(
            action=DecisionAction.AUTO,
            confidence_score=0.95,
            confidence_band="HIGH",
            reasoning="High confidence detection",
            guidance="Proceed automatically",
        )
        
        assert policy.action == DecisionAction.AUTO
        assert policy.confidence_score == 0.95
        assert policy.confidence_band == "HIGH"
        assert policy.reasoning == "High confidence detection"
        assert policy.guidance == "Proceed automatically"
    
    def test_is_auto_processable(self):
        """Test auto-processable check on policy"""
        auto_policy = ActionPolicy(
            action=DecisionAction.AUTO,
            confidence_score=0.95,
            confidence_band="HIGH",
            reasoning="Test",
            guidance="Test",
        )
        assert auto_policy.is_auto_processable() is True
        
        warn_policy = ActionPolicy(
            action=DecisionAction.WARN,
            confidence_score=0.80,
            confidence_band="MEDIUM",
            reasoning="Test",
            guidance="Test",
        )
        assert warn_policy.is_auto_processable() is False
    
    def test_requires_warning(self):
        """Test warning requirement check"""
        warn_policy = ActionPolicy(
            action=DecisionAction.WARN,
            confidence_score=0.80,
            confidence_band="MEDIUM",
            reasoning="Test",
            guidance="Test",
        )
        assert warn_policy.requires_warning() is True
        
        auto_policy = ActionPolicy(
            action=DecisionAction.AUTO,
            confidence_score=0.95,
            confidence_band="HIGH",
            reasoning="Test",
            guidance="Test",
        )
        assert auto_policy.requires_warning() is False
    
    def test_requires_escalation(self):
        """Test escalation requirement check"""
        escalate_policy = ActionPolicy(
            action=DecisionAction.ESCALATE,
            confidence_score=0.65,
            confidence_band="LOW",
            reasoning="Test",
            guidance="Test",
        )
        assert escalate_policy.requires_escalation() is True
        
        auto_policy = ActionPolicy(
            action=DecisionAction.AUTO,
            confidence_score=0.95,
            confidence_band="HIGH",
            reasoning="Test",
            guidance="Test",
        )
        assert escalate_policy.requires_escalation() is True


# ============================================================================
# CONFIDENCE POLICY SERVICE TESTS
# ============================================================================

class TestConfidencePolicyService:
    """Tests for ConfidencePolicyService"""
    
    def test_service_initialization_default(self):
        """Test service initialization with default thresholds"""
        service = ConfidencePolicyService()
        thresholds = service.get_thresholds()
        
        assert thresholds["high_threshold"] == 0.90
        assert thresholds["medium_threshold"] == 0.70
    
    def test_service_initialization_custom(self):
        """Test service initialization with custom thresholds"""
        service = ConfidencePolicyService(
            high_threshold=0.85,
            medium_threshold=0.65
        )
        thresholds = service.get_thresholds()
        
        assert thresholds["high_threshold"] == 0.85
        assert thresholds["medium_threshold"] == 0.65
    
    def test_service_invalid_thresholds(self):
        """Test service rejects invalid thresholds"""
        # medium > high (invalid)
        with pytest.raises(ValueError):
            ConfidencePolicyService(high_threshold=0.70, medium_threshold=0.90)
        
        # high > 1.0 (invalid)
        with pytest.raises(ValueError):
            ConfidencePolicyService(high_threshold=1.1, medium_threshold=0.70)
        
        # medium < 0.0 (invalid)
        with pytest.raises(ValueError):
            ConfidencePolicyService(high_threshold=0.90, medium_threshold=-0.1)
    
    def test_get_action_high(self):
        """Test get_action for high confidence"""
        service = ConfidencePolicyService()
        
        assert service.get_action(0.95) == DecisionAction.AUTO
        assert service.get_action(0.90) == DecisionAction.AUTO
    
    def test_get_action_medium(self):
        """Test get_action for medium confidence"""
        service = ConfidencePolicyService()
        
        assert service.get_action(0.85) == DecisionAction.WARN
        assert service.get_action(0.70) == DecisionAction.WARN
    
    def test_get_action_low(self):
        """Test get_action for low confidence"""
        service = ConfidencePolicyService()
        
        assert service.get_action(0.65) == DecisionAction.ESCALATE
        assert service.get_action(0.50) == DecisionAction.ESCALATE
    
    def test_resolve_action_policy_auto(self):
        """Test resolve_action_policy for AUTO action"""
        service = ConfidencePolicyService()
        policy = service.resolve_action_policy(0.95, uc_type="UC-01")
        
        assert policy.action == DecisionAction.AUTO
        assert policy.confidence_score == 0.95
        assert policy.confidence_band == "HIGH"
        assert "high confidence" in policy.reasoning.lower()
        assert "proceed automatically" in policy.guidance.lower()
    
    def test_resolve_action_policy_warn(self):
        """Test resolve_action_policy for WARN action"""
        service = ConfidencePolicyService()
        policy = service.resolve_action_policy(0.80, uc_type="UC-02")
        
        assert policy.action == DecisionAction.WARN
        assert policy.confidence_score == 0.80
        assert policy.confidence_band == "MEDIUM"
        assert "medium confidence" in policy.reasoning.lower()
        assert "warning" in policy.guidance.lower()
    
    def test_resolve_action_policy_escalate(self):
        """Test resolve_action_policy for ESCALATE action"""
        service = ConfidencePolicyService()
        policy = service.resolve_action_policy(0.65, uc_type="UC-03")
        
        assert policy.action == DecisionAction.ESCALATE
        assert policy.confidence_score == 0.65
        assert policy.confidence_band == "LOW"
        assert "low confidence" in policy.reasoning.lower()
        assert "manual review" in policy.guidance.lower()
    
    def test_resolve_action_policy_boundary_high(self):
        """Test boundary at high threshold (0.90)"""
        service = ConfidencePolicyService()
        
        policy_at = service.resolve_action_policy(0.90)
        assert policy_at.action == DecisionAction.AUTO
        
        policy_below = service.resolve_action_policy(0.89)
        assert policy_below.action == DecisionAction.WARN
    
    def test_resolve_action_policy_boundary_medium(self):
        """Test boundary at medium threshold (0.70)"""
        service = ConfidencePolicyService()
        
        policy_at = service.resolve_action_policy(0.70)
        assert policy_at.action == DecisionAction.WARN
        
        policy_below = service.resolve_action_policy(0.69)
        assert policy_below.action == DecisionAction.ESCALATE


# ============================================================================
# GLOBAL POLICY TESTS
# ============================================================================

class TestGlobalConfidencePolicy:
    """Tests for global policy singleton"""
    
    def setup_method(self):
        """Reset global policy before each test"""
        reset_confidence_policy()
    
    def test_get_global_policy(self):
        """Test getting global policy instance"""
        policy1 = get_confidence_policy()
        policy2 = get_confidence_policy()
        
        # Should return same instance (singleton)
        assert policy1 is policy2
    
    def test_global_policy_default_thresholds(self):
        """Test global policy uses default thresholds"""
        policy = get_confidence_policy()
        thresholds = policy.get_thresholds()
        
        assert thresholds["high_threshold"] == 0.90
        assert thresholds["medium_threshold"] == 0.70
    
    def test_reset_global_policy(self):
        """Test resetting global policy"""
        policy1 = get_confidence_policy()
        
        reset_confidence_policy()
        
        policy2 = get_confidence_policy()
        
        # Should be different instances after reset
        assert policy1 is not policy2


# ============================================================================
# INTEGRATION TESTS
# ============================================================================

class TestConfidencePolicyIntegration:
    """Integration tests for confidence policy system"""
    
    def test_end_to_end_auto_flow(self):
        """Test end-to-end flow for AUTO action"""
        service = ConfidencePolicyService()
        
        # High confidence scenario
        confidence_score = 0.97
        action = service.get_action(confidence_score)
        policy = service.resolve_action_policy(confidence_score, uc_type="UC-01")
        
        assert action == DecisionAction.AUTO
        assert policy.action == DecisionAction.AUTO
        assert policy.is_auto_processable() is True
        assert policy.requires_warning() is False
        assert policy.requires_escalation() is False
    
    def test_end_to_end_warn_flow(self):
        """Test end-to-end flow for WARN action"""
        service = ConfidencePolicyService()
        
        # Medium confidence scenario
        confidence_score = 0.80
        action = service.get_action(confidence_score)
        policy = service.resolve_action_policy(confidence_score, uc_type="UC-02")
        
        assert action == DecisionAction.WARN
        assert policy.action == DecisionAction.WARN
        assert policy.is_auto_processable() is False
        assert policy.requires_warning() is True
        assert policy.requires_escalation() is False
    
    def test_end_to_end_escalate_flow(self):
        """Test end-to-end flow for ESCALATE action"""
        service = ConfidencePolicyService()
        
        # Low confidence scenario
        confidence_score = 0.65
        action = service.get_action(confidence_score)
        policy = service.resolve_action_policy(confidence_score, uc_type="UC-03")
        
        assert action == DecisionAction.ESCALATE
        assert policy.action == DecisionAction.ESCALATE
        assert policy.is_auto_processable() is False
        assert policy.requires_warning() is False
        assert policy.requires_escalation() is True
    
    def test_confidence_score_range_coverage(self):
        """Test all confidence score ranges (0.0 - 1.0)"""
        service = ConfidencePolicyService()
        
        # Test every 0.05 increment
        for score in [i * 0.05 for i in range(21)]:  # 0.0, 0.05, 0.10, ..., 1.0
            action = service.get_action(score)
            policy = service.resolve_action_policy(score)
            
            # Verify action matches policy
            assert action == policy.action
            
            # Verify band matches action
            if score >= 0.90:
                assert action == DecisionAction.AUTO
                assert policy.confidence_band == "HIGH"
            elif score >= 0.70:
                assert action == DecisionAction.WARN
                assert policy.confidence_band == "MEDIUM"
            else:
                assert action == DecisionAction.ESCALATE
                assert policy.confidence_band == "LOW"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
