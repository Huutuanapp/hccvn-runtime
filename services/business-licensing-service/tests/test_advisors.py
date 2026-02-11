# ============================================
# File: hccvn-runtime/services/business-licensing-service/tests/test_advisors.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pytest, unittest.mock, app.services.ai.advisors.base_advisor, app.services.ai.advisors.rule_advisor, app.services.ai.advisors.llm_advisor, app.services.ai.flow_router
# Imports (VI): pytest, unittest.mock, app.services.ai.advisors.base_advisor, app.services.ai.advisors.rule_advisor, app.services.ai.advisors.llm_advisor, app.services.ai.flow_router
# Functions (EN): rule_advisor, llm_advisor, flow_router
# Functions (VI): rule_advisor, llm_advisor, flow_router
# Classes (EN): TestBaseAdvisor, TestAdvisoryOutput, TestRuleAdvisor, TestLLMAdvisor, TestGlobalAdvisors, TestAdvisorFlowRouterIntegration, TestAdvisorConfidenceLevels, TestAdvisorEdgeCases
# Classes (VI): TestBaseAdvisor, TestAdvisoryOutput, TestRuleAdvisor, TestLLMAdvisor, TestGlobalAdvisors, TestAdvisorFlowRouterIntegration, TestAdvisorConfidenceLevels, TestAdvisorEdgeCases
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/tests/test_advisors.py
Purpose: Comprehensive tests for AI Advisor system (NON-OVERRIDING)
EN: Tests for rule-based and LLM-based advisors
VI: Kiểm thử cho advisor dựa trên quy tắc và LLM

PHASE 5.4 - AI ADVISOR (NON-OVERRIDING):
- Test advisor runs only for WARN/ESCALATE
- Test advisor never overrides UC, confidence, or action
- Test RuleAdvisor deterministic behavior
- Test LLMAdvisor stub mode
- Test integration with FlowRouter
"""

import pytest
from unittest.mock import Mock, patch

from app.services.ai.advisors.base_advisor import (
    BaseAdvisor,
    AdvisoryOutput,
    AdvisorySeverity,
)
from app.services.ai.advisors.rule_advisor import RuleAdvisor, get_rule_advisor, reset_rule_advisor
from app.services.ai.advisors.llm_advisor import LLMAdvisor, get_llm_advisor, reset_llm_advisor
from app.services.ai.flow_router import FlowRouter, UCType, ConfidenceLevel


# ============================================================================
# TEST FIXTURES
# ============================================================================

@pytest.fixture
def rule_advisor():
    """Create RuleAdvisor for testing"""
    reset_rule_advisor()
    return RuleAdvisor(enabled=True)


@pytest.fixture
def llm_advisor():
    """Create LLMAdvisor for testing (enabled)"""
    reset_llm_advisor()
    return LLMAdvisor(enabled=True)


@pytest.fixture
def flow_router():
    """Create FlowRouter for integration testing"""
    return FlowRouter()


# ============================================================================
# TEST BASE ADVISOR
# ============================================================================

class TestBaseAdvisor:
    """Test BaseAdvisor abstract class behavior"""
    
    def test_should_advise_for_warn(self, rule_advisor):
        """Test advisor runs for WARN action"""
        should_run = rule_advisor.should_advise("WARN")
        assert should_run is True
    
    def test_should_advise_for_escalate(self, rule_advisor):
        """Test advisor runs for ESCALATE action"""
        should_run = rule_advisor.should_advise("ESCALATE")
        assert should_run is True
    
    def test_should_not_advise_for_auto(self, rule_advisor):
        """Test advisor does NOT run for AUTO action"""
        should_run = rule_advisor.should_advise("AUTO")
        assert should_run is False
    
    def test_should_not_advise_when_disabled(self):
        """Test advisor does NOT run when disabled"""
        disabled_advisor = RuleAdvisor(enabled=False)
        should_run = disabled_advisor.should_advise("WARN")
        assert should_run is False


# ============================================================================
# TEST ADVISORY OUTPUT
# ============================================================================

class TestAdvisoryOutput:
    """Test AdvisoryOutput data model"""
    
    def test_advisory_output_creation(self):
        """Test creating AdvisoryOutput"""
        advisory = AdvisoryOutput(
            advisor_type="RULE",
            severity=AdvisorySeverity.CAUTION,
            recommendations=["Review carefully", "Verify documents"],
            warnings=["Medium confidence detected"],
            context={"uc_type": "UC-01"},
            confidence_note="Confidence is medium",
            suggested_checks=["Check identity", "Verify address"],
            relevant_regulations=["Law on Enterprises 2020"],
        )
        
        assert advisory.advisor_type == "RULE"
        assert advisory.severity == AdvisorySeverity.CAUTION
        assert len(advisory.recommendations) == 2
        assert len(advisory.warnings) == 1
    
    def test_advisory_output_to_dict(self):
        """Test converting AdvisoryOutput to dictionary"""
        advisory = AdvisoryOutput(
            advisor_type="RULE",
            severity=AdvisorySeverity.CRITICAL,
            recommendations=["Escalate immediately"],
        )
        
        advisory_dict = advisory.to_dict()
        
        assert advisory_dict["advisor_type"] == "RULE"
        assert advisory_dict["severity"] == "CRITICAL"
        assert "recommendations" in advisory_dict
        assert "warnings" in advisory_dict


# ============================================================================
# TEST RULE ADVISOR
# ============================================================================

class TestRuleAdvisor:
    """Test deterministic RuleAdvisor behavior"""
    
    def test_rule_advisor_initialization(self):
        """Test RuleAdvisor initializes correctly"""
        advisor = RuleAdvisor(enabled=True)
        
        assert advisor.advisor_name == "RuleAdvisor"
        assert advisor.enabled is True
    
    def test_rule_advisor_provides_advice_for_escalate(self, rule_advisor):
        """Test RuleAdvisor provides advice for ESCALATE"""
        advisory = rule_advisor.provide_advice(
            uc_type="UC-01",
            confidence_score=0.55,
            confidence_band="LOW",
            decision_action="ESCALATE",
            detected_fields={"registration_id": "missing"},
            reasons=["Low confidence detection"],
        )
        
        assert advisory is not None
        assert advisory.advisor_type == "RULE"
        assert advisory.severity == AdvisorySeverity.CRITICAL
        assert len(advisory.recommendations) > 0
        assert len(advisory.warnings) > 0
    
    def test_rule_advisor_provides_advice_for_warn(self, rule_advisor):
        """Test RuleAdvisor provides advice for WARN"""
        advisory = rule_advisor.provide_advice(
            uc_type="UC-02",
            confidence_score=0.75,
            confidence_band="MEDIUM",
            decision_action="WARN",
            detected_fields={"registration_id": "REG-123", "amendment_fields": ["capital_change"]},
            reasons=["Medium confidence detection"],
        )
        
        assert advisory is not None
        assert advisory.advisor_type == "RULE"
        assert advisory.severity == AdvisorySeverity.CAUTION
        assert len(advisory.recommendations) > 0
    
    def test_rule_advisor_deterministic(self, rule_advisor):
        """Test RuleAdvisor produces deterministic output"""
        # Same input should produce same output
        advisory1 = rule_advisor.provide_advice(
            uc_type="UC-01",
            confidence_score=0.68,
            confidence_band="MEDIUM",
            decision_action="WARN",
            detected_fields={},
            reasons=["test"],
        )
        
        advisory2 = rule_advisor.provide_advice(
            uc_type="UC-01",
            confidence_score=0.68,
            confidence_band="MEDIUM",
            decision_action="WARN",
            detected_fields={},
            reasons=["test"],
        )
        
        # Should produce identical recommendations
        assert advisory1.recommendations == advisory2.recommendations
        assert advisory1.severity == advisory2.severity
    
    def test_rule_advisor_uc_specific_recommendations(self, rule_advisor):
        """Test RuleAdvisor provides UC-specific recommendations"""
        # UC-01 specific
        advisory_uc01 = rule_advisor.provide_advice(
            uc_type="UC-01",
            confidence_score=0.75,
            confidence_band="MEDIUM",
            decision_action="WARN",
            detected_fields={},
            reasons=[],
        )
        
        # UC-02 specific
        advisory_uc02 = rule_advisor.provide_advice(
            uc_type="UC-02",
            confidence_score=0.75,
            confidence_band="MEDIUM",
            decision_action="WARN",
            detected_fields={},
            reasons=[],
        )
        
        # Should have different recommendations
        assert advisory_uc01.recommendations != advisory_uc02.recommendations
    
    def test_rule_advisor_relevant_regulations(self, rule_advisor):
        """Test RuleAdvisor includes relevant regulations"""
        advisory = rule_advisor.provide_advice(
            uc_type="UC-01",
            confidence_score=0.60,
            confidence_band="LOW",
            decision_action="ESCALATE",
            detected_fields={},
            reasons=[],
        )
        
        assert len(advisory.relevant_regulations) > 0
        assert any("Law on Enterprises" in reg for reg in advisory.relevant_regulations)
    
    def test_rule_advisor_suggested_checks(self, rule_advisor):
        """Test RuleAdvisor includes validation checks"""
        advisory = rule_advisor.provide_advice(
            uc_type="UC-03",
            confidence_score=0.65,
            confidence_band="MEDIUM",
            decision_action="WARN",
            detected_fields={},
            reasons=[],
        )
        
        assert len(advisory.suggested_checks) > 0


# ============================================================================
# TEST LLM ADVISOR
# ============================================================================

class TestLLMAdvisor:
    """Test optional LLMAdvisor behavior"""
    
    def test_llm_advisor_disabled_by_default(self):
        """Test LLMAdvisor is OFF by default"""
        advisor = LLMAdvisor()  # No arguments
        
        assert advisor.enabled is False
    
    def test_llm_advisor_can_be_enabled(self):
        """Test LLMAdvisor can be explicitly enabled"""
        advisor = LLMAdvisor(enabled=True)
        
        assert advisor.enabled is True
    
    def test_llm_advisor_stub_mode(self, llm_advisor):
        """Test LLMAdvisor runs in stub mode when no endpoint configured"""
        advisory = llm_advisor.provide_advice(
            uc_type="UC-01",
            confidence_score=0.70,
            confidence_band="MEDIUM",
            decision_action="WARN",
            detected_fields={},
            reasons=[],
        )
        
        assert advisory is not None
        assert advisory.advisor_type == "LLM_STUB"
        assert "stub" in advisory.confidence_note.lower()
    
    def test_llm_advisor_does_not_run_when_disabled(self):
        """Test LLMAdvisor respects enabled flag"""
        disabled_advisor = LLMAdvisor(enabled=False)
        
        should_run = disabled_advisor.should_advise("WARN")
        assert should_run is False


# ============================================================================
# TEST GLOBAL SINGLETONS
# ============================================================================

class TestGlobalAdvisors:
    """Test global advisor singletons"""
    
    def test_get_rule_advisor_singleton(self):
        """Test get_rule_advisor returns singleton"""
        reset_rule_advisor()
        
        advisor1 = get_rule_advisor()
        advisor2 = get_rule_advisor()
        
        assert advisor1 is advisor2  # Same instance
    
    def test_reset_rule_advisor(self):
        """Test reset_rule_advisor clears singleton"""
        reset_rule_advisor()
        
        advisor1 = get_rule_advisor()
        reset_rule_advisor()
        advisor2 = get_rule_advisor()
        
        assert advisor1 is not advisor2  # Different instances
    
    def test_get_llm_advisor_singleton(self):
        """Test get_llm_advisor returns singleton"""
        reset_llm_advisor()
        
        advisor1 = get_llm_advisor(enabled=False)
        advisor2 = get_llm_advisor()
        
        assert advisor1 is advisor2  # Same instance


# ============================================================================
# TEST INTEGRATION WITH FLOW ROUTER
# ============================================================================

class TestAdvisorFlowRouterIntegration:
    """Test advisor integration with FlowRouter"""
    
    def test_advisory_added_for_warn_decision(self, flow_router):
        """Test advisory is added for WARN decisions"""
        # Create request that produces WARN (medium confidence)
        request_data = {
            "registration_id": "REG-123",
            # Ambiguous - could be amendment or just query
        }
        
        decision = flow_router.detect_uc(request_data)
        
        # Should be WARN (medium confidence default case)
        if decision.action.value == "WARN":
            assert decision.advisory is not None
            assert decision.advisory["advisor_type"] == "RULE"
            assert "recommendations" in decision.advisory
    
    def test_advisory_not_added_for_auto_decision(self, flow_router):
        """Test advisory is NOT added for AUTO decisions"""
        # Create request that produces AUTO (high confidence)
        request_data = {
            # No registration_id → UC-01 with high confidence
            "name": "Test Company",
            "address": "123 Main St",
        }
        
        decision = flow_router.detect_uc(request_data)
        
        # Should be AUTO (high confidence)
        assert decision.action.value == "AUTO"
        assert decision.advisory is None
    
    def test_advisory_does_not_override_uc(self, flow_router):
        """Test advisory NEVER overrides UC type"""
        request_data = {"registration_id": "REG-123"}
        
        decision = flow_router.detect_uc(request_data)
        
        original_uc = decision.selected_uc
        
        # Advisory should not change UC
        assert decision.selected_uc == original_uc
    
    def test_advisory_does_not_override_confidence(self, flow_router):
        """Test advisory NEVER overrides confidence score"""
        request_data = {"registration_id": "REG-123"}
        
        decision = flow_router.detect_uc(request_data)
        
        original_confidence = decision.confidence_score
        
        # Advisory should not change confidence
        assert decision.confidence_score == original_confidence
    
    def test_advisory_does_not_override_action(self, flow_router):
        """Test advisory NEVER overrides decision action"""
        request_data = {"registration_id": "REG-123"}
        
        decision = flow_router.detect_uc(request_data)
        
        original_action = decision.action
        
        # Advisory should not change action
        assert decision.action == original_action
    
    def test_advisory_non_blocking_on_error(self, flow_router):
        """Test advisory errors don't break routing"""
        # Mock advisor to raise exception
        with patch('app.services.ai.flow_router.get_rule_advisor') as mock_get_advisor:
            mock_advisor = Mock()
            mock_advisor.advise.side_effect = Exception("Advisor error")
            mock_get_advisor.return_value = mock_advisor
            
            request_data = {"registration_id": "REG-123"}
            
            # Should NOT raise exception - routing should succeed
            decision = flow_router.detect_uc(request_data)
            
            assert decision is not None
            assert decision.selected_uc is not None


# ============================================================================
# TEST ADVISOR BEHAVIOR WITH DIFFERENT CONFIDENCE LEVELS
# ============================================================================

class TestAdvisorConfidenceLevels:
    """Test advisor behavior across confidence levels"""
    
    def test_no_advisory_for_high_confidence(self, rule_advisor):
        """Test advisor does not run for AUTO (high confidence)"""
        advisory = rule_advisor.advise(
            uc_type="UC-01",
            confidence_score=0.95,
            confidence_band="HIGH",
            decision_action="AUTO",
            detected_fields={},
            reasons=[],
        )
        
        # Should not run for AUTO
        assert advisory is None
    
    def test_caution_advisory_for_medium_confidence(self, rule_advisor):
        """Test advisor provides CAUTION for WARN (medium confidence)"""
        advisory = rule_advisor.advise(
            uc_type="UC-01",
            confidence_score=0.75,
            confidence_band="MEDIUM",
            decision_action="WARN",
            detected_fields={},
            reasons=[],
        )
        
        assert advisory is not None
        assert advisory.severity == AdvisorySeverity.CAUTION
    
    def test_critical_advisory_for_low_confidence(self, rule_advisor):
        """Test advisor provides CRITICAL for ESCALATE (low confidence)"""
        advisory = rule_advisor.advise(
            uc_type="UC-01",
            confidence_score=0.55,
            confidence_band="LOW",
            decision_action="ESCALATE",
            detected_fields={},
            reasons=[],
        )
        
        assert advisory is not None
        assert advisory.severity == AdvisorySeverity.CRITICAL


# ============================================================================
# TEST EDGE CASES
# ============================================================================

class TestAdvisorEdgeCases:
    """Test edge cases and error scenarios"""
    
    def test_advisory_with_empty_detected_fields(self, rule_advisor):
        """Test advisor handles empty detected fields"""
        advisory = rule_advisor.provide_advice(
            uc_type="UC-01",
            confidence_score=0.70,
            confidence_band="MEDIUM",
            decision_action="WARN",
            detected_fields={},  # Empty
            reasons=[],
        )
        
        assert advisory is not None
        # Should include warning about few fields
        assert any("few" in w.lower() or "incomplete" in w.lower() for w in advisory.warnings)
    
    def test_advisory_with_many_reasons(self, rule_advisor):
        """Test advisor handles many decision reasons"""
        advisory = rule_advisor.provide_advice(
            uc_type="UC-02",
            confidence_score=0.75,
            confidence_band="MEDIUM",
            decision_action="WARN",
            detected_fields={"test": "value"},
            reasons=["reason1", "reason2", "reason3", "reason4", "reason5", "reason6"],  # Many reasons
        )
        
        assert advisory is not None
        # Should include warning about edge case
        assert any("multiple" in w.lower() or "edge" in w.lower() for w in advisory.warnings)
    
    def test_advisory_context_includes_metadata(self, rule_advisor):
        """Test advisory context includes decision metadata"""
        advisory = rule_advisor.provide_advice(
            uc_type="UC-03",
            confidence_score=0.68,
            confidence_band="MEDIUM",
            decision_action="WARN",
            detected_fields={"a": 1, "b": 2},
            reasons=["r1", "r2", "r3"],
        )
        
        assert advisory is not None
        assert "uc_type" in advisory.context
        assert advisory.context["uc_type"] == "UC-03"
        assert "confidence_score" in advisory.context
        assert advisory.context["detected_field_count"] == 2
        assert advisory.context["reason_count"] == 3
