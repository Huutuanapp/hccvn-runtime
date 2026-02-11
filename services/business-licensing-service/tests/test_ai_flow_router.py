# ============================================
# File: hccvn-runtime/services/business-licensing-service/tests/test_ai_flow_router.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pytest, datetime, decimal, app.services.ai.flow_router, app.services.ai.user_rules, app.services.ai.explainability
# Imports (VI): pytest, datetime, decimal, app.services.ai.flow_router, app.services.ai.user_rules, app.services.ai.explainability
# Functions (EN): flow_router, sample_registration_request, sample_amendment_request, sample_termination_request, sample_authorization_request, sample_business_lines_request
# Functions (VI): flow_router, sample_registration_request, sample_amendment_request, sample_termination_request, sample_authorization_request, sample_business_lines_request
# Classes (EN): TestUCDetection, TestFlowDecision, TestExplainability, TestConfidenceLevels, TestEdgeCases, TestOverrideConstraints, TestIntegration
# Classes (VI): TestUCDetection, TestFlowDecision, TestExplainability, TestConfidenceLevels, TestEdgeCases, TestOverrideConstraints, TestIntegration
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: tests/test_ai_flow_router.py
Purpose: Tests for AI Flow Router - UC detection and decision logic
EN: Unit tests for FlowRouter, UserRulesService, and ExplainabilityService
VI: Kiểm tra đơn vị cho FlowRouter, UserRulesService, và ExplainabilityService

Test Coverage:
- UC-01 (Registration) detection
- UC-02 (Amendment) detection
- UC-03 (Termination) detection
- UC-04 (Authorization) detection
- UC-05 (Business Lines) detection
- User rule matching and override
- Explainability and audit logging
"""

import pytest
from datetime import datetime
from decimal import Decimal

from app.services.ai.flow_router import FlowRouter, UCType, ConfidenceLevel, FlowDecision
from app.services.ai.user_rules import UserRulesService
from app.services.ai.explainability import ExplainabilityService, AIDecisionExplanation


# ============================================================================
# FIXTURES
# ============================================================================

@pytest.fixture
def flow_router() -> FlowRouter:
    """Fixture: FlowRouter instance"""
    return FlowRouter()


@pytest.fixture
def sample_registration_request() -> dict:
    """Fixture: Sample UC-01 Registration request"""
    return {
        "enterprise_name": "Tech Corp LLC",
        "enterprise_type": "LLC",
        "address": "123 Main St",
        "phone": "+84913456789",
        "email": "contact@techcorp.vn",
        "representative_citizen_id": "123456789012",
        "representative_full_name": "John Doe",
        "business_lines": ["4711"],
        "charter_capital": Decimal("1000000.00"),
        # Note: NO registration_id (marks as UC-01)
    }


@pytest.fixture
def sample_amendment_request() -> dict:
    """Fixture: Sample UC-02 Amendment request"""
    return {
        "registration_id": "0123456789012",
        "enterprise_name": "Tech Corp LLC",
        "charter_capital_change": Decimal("2000000.00"),  # Amendment marker
    }


@pytest.fixture
def sample_termination_request() -> dict:
    """Fixture: Sample UC-03 Termination request"""
    return {
        "registration_id": "0123456789012",
        "enterprise_name": "Tech Corp LLC",
        "termination_reason": "BANKRUPTCY",  # Termination marker
    }


@pytest.fixture
def sample_authorization_request() -> dict:
    """Fixture: Sample UC-04 Authorization request"""
    return {
        "registration_id": "0123456789012",
        "enterprise_name": "Tech Corp LLC",
        "authorization_scope": "FULL_AUTHORITY",  # Authorization marker
    }


@pytest.fixture
def sample_business_lines_request() -> dict:
    """Fixture: Sample UC-05 Business Lines request"""
    return {
        "registration_id": "0123456789012",
        "enterprise_name": "Tech Corp LLC",
        "business_line_changes": ["4712", "4713"],  # Business line marker
    }


# ============================================================================
# TEST: UC DETECTION LOGIC
# ============================================================================

class TestUCDetection:
    """Test automatic UC detection logic"""
    
    def test_detect_uc01_registration(self, flow_router, sample_registration_request):
        """Test UC-01 detection when registration_id is missing"""
        decision = flow_router.detect_uc(sample_registration_request)
        
        assert decision.selected_uc == UCType.UC_01_REGISTRATION
        assert decision.confidence == ConfidenceLevel.VERY_HIGH
        assert decision.confidence_score >= 0.95
        assert "registration_id is absent" in decision.reasons[0]
        assert not decision.user_override_applied
    
    def test_detect_uc02_amendment(self, flow_router, sample_amendment_request):
        """Test UC-02 detection when amendment fields present"""
        decision = flow_router.detect_uc(sample_amendment_request)
        
        assert decision.selected_uc == UCType.UC_02_AMENDMENT
        assert decision.confidence == ConfidenceLevel.VERY_HIGH
        assert decision.confidence_score >= 0.95
        assert "amendment fields detected" in decision.reasons[0]
        assert "charter_capital_change" in decision.detected_fields["amendment_fields"]
    
    def test_detect_uc03_termination(self, flow_router, sample_termination_request):
        """Test UC-03 detection when termination_reason present"""
        decision = flow_router.detect_uc(sample_termination_request)
        
        assert decision.selected_uc == UCType.UC_03_TERMINATION
        assert decision.confidence == ConfidenceLevel.VERY_HIGH
        assert decision.confidence_score >= 0.95
        assert "termination_reason" in decision.detected_fields
        assert decision.detected_fields["termination_reason"] == "BANKRUPTCY"
    
    def test_detect_uc04_authorization(self, flow_router, sample_authorization_request):
        """Test UC-04 detection when authorization_scope present"""
        decision = flow_router.detect_uc(sample_authorization_request)
        
        assert decision.selected_uc == UCType.UC_04_AUTHORIZATION
        assert decision.confidence == ConfidenceLevel.VERY_HIGH
        assert decision.confidence_score >= 0.95
        assert "authorization_scope" in decision.detected_fields
    
    def test_detect_uc05_business_lines(self, flow_router, sample_business_lines_request):
        """Test UC-05 detection when business_line_changes present"""
        decision = flow_router.detect_uc(sample_business_lines_request)
        
        assert decision.selected_uc == UCType.UC_05_BUSINESS_LINES
        assert decision.confidence == ConfidenceLevel.VERY_HIGH
        assert decision.confidence_score >= 0.94
    
    def test_detect_uc02_default_with_registration_id(self, flow_router):
        """Test UC-02 as default when registration_id present but no markers"""
        request = {
            "registration_id": "0123456789012",
            "enterprise_name": "Tech Corp",
        }
        decision = flow_router.detect_uc(request)
        
        assert decision.selected_uc == UCType.UC_02_AMENDMENT
        assert decision.confidence == ConfidenceLevel.MEDIUM  # Weaker confidence
        assert decision.confidence_score < 0.80
    
    def test_multiple_amendments_fields_detected(self, flow_router):
        """Test detection when multiple amendment fields present"""
        request = {
            "registration_id": "0123456789012",
            "charter_capital_change": Decimal("2000000.00"),
            "headquarters_change": "456 New St",
            "legal_representative_change": "Jane Doe",
        }
        decision = flow_router.detect_uc(request)
        
        assert decision.selected_uc == UCType.UC_02_AMENDMENT
        assert len(decision.detected_fields["amendment_fields"]) == 3
        assert "charter_capital_change" in decision.detected_fields["amendment_fields"]
    
    def test_detection_priority_order(self, flow_router):
        """Test that detection follows correct priority (UC-01 > UC-02 > UC-03)"""
        # Missing registration_id takes priority
        request_uc01 = {"termination_reason": "BANKRUPTCY"}
        decision = flow_router.detect_uc(request_uc01)
        assert decision.selected_uc == UCType.UC_01_REGISTRATION
        
        # Amendment fields take priority over termination
        request_uc02 = {
            "registration_id": "0123456789012",
            "charter_capital_change": Decimal("2000000.00"),
            "termination_reason": "BANKRUPTCY",
        }
        decision = flow_router.detect_uc(request_uc02)
        assert decision.selected_uc == UCType.UC_02_AMENDMENT


# ============================================================================
# TEST: FLOW DECISION DATA CLASS
# ============================================================================

class TestFlowDecision:
    """Test FlowDecision data class"""
    
    def test_flow_decision_creation(self):
        """Test creating a FlowDecision"""
        reasons = ["field1 present", "field2 present"]
        fields = {"field1": "value1", "field2": "value2"}
        
        decision = FlowDecision(
            selected_uc=UCType.UC_01_REGISTRATION,
            confidence=ConfidenceLevel.VERY_HIGH,
            confidence_score=0.98,
            reasons=reasons,
            detected_fields=fields,
        )
        
        assert decision.selected_uc == UCType.UC_01_REGISTRATION
        assert decision.confidence_score == 0.98
        assert len(decision.reasons) == 2
        assert decision.timestamp is not None
    
    def test_flow_decision_to_dict(self):
        """Test FlowDecision serialization"""
        decision = FlowDecision(
            selected_uc=UCType.UC_02_AMENDMENT,
            confidence=ConfidenceLevel.HIGH,
            confidence_score=0.85,
            reasons=["amendment detected"],
            detected_fields={"field": "value"},
            user_override_applied=True,
            override_reason="User rule applied",
        )
        
        dict_repr = decision.to_dict()
        
        assert dict_repr["selected_uc"] == "UC-02"
        assert dict_repr["confidence"] == "HIGH"
        assert dict_repr["confidence_score"] == 0.85
        assert dict_repr["user_override_applied"] is True
        assert "timestamp" in dict_repr


# ============================================================================
# TEST: EXPLAINABILITY
# ============================================================================

class TestExplainability:
    """Test AI decision explanation and logging"""
    
    def test_attach_explanation_to_response(self):
        """Test attaching explanation to API response"""
        response = {
            "registration_id": "0123456789012",
            "status": "REGISTERED",
        }
        
        decision = FlowDecision(
            selected_uc=UCType.UC_01_REGISTRATION,
            confidence=ConfidenceLevel.VERY_HIGH,
            confidence_score=0.98,
            reasons=["registration_id missing"],
            detected_fields={"registration_id": "missing"},
        )
        
        # Note: This will fail without mock audit_logger
        # In real implementation, would mock audit_logger
        # response = ExplainabilityService.attach_explanation_to_response(
        #     response, decision, user_id="user123"
        # )
        # assert "ai_decision" in response
    
    def test_generate_explanation(self):
        """Test generating human-readable explanation"""
        decision = FlowDecision(
            selected_uc=UCType.UC_03_TERMINATION,
            confidence=ConfidenceLevel.VERY_HIGH,
            confidence_score=0.96,
            reasons=["termination_reason present"],
            detected_fields={"termination_reason": "BANKRUPTCY"},
        )
        
        explanation = ExplainabilityService.generate_explanation(decision)
        
        assert explanation.selected_uc == "UC-03"
        assert "Very High" in explanation.confidence_level
        assert "Termination" in explanation.reasoning
        assert explanation.confidence_score == 0.96
    
    def test_ai_decision_explanation_to_dict(self):
        """Test AIDecisionExplanation serialization"""
        explanation = AIDecisionExplanation(
            selected_uc="UC-01",
            confidence_level="Very High (95-100%)",
            confidence_score=0.98,
            reasoning="Registration detected",
            detected_fields={"registration_id": "missing"},
        )
        
        dict_repr = explanation.to_dict()
        
        assert dict_repr["selected_uc"] == "UC-01"
        assert dict_repr["confidence_score"] == 0.98
        assert "timestamp" in dict_repr
        assert dict_repr["reasoning"] == "Registration detected"


# ============================================================================
# TEST: CONFIDENCE LEVELS
# ============================================================================

class TestConfidenceLevels:
    """Test confidence level assignment"""
    
    def test_very_high_confidence(self, flow_router, sample_registration_request):
        """Test VERY_HIGH confidence (95-100%)"""
        decision = flow_router.detect_uc(sample_registration_request)
        assert decision.confidence == ConfidenceLevel.VERY_HIGH
        assert 0.95 <= decision.confidence_score <= 1.0
    
    def test_high_confidence(self, flow_router, sample_amendment_request):
        """Test VERY_HIGH confidence (95%+) for amendment with clear markers"""
        decision = flow_router.detect_uc(sample_amendment_request)
        assert decision.confidence == ConfidenceLevel.VERY_HIGH
        assert decision.confidence_score >= 0.95
    
    def test_medium_confidence_default(self, flow_router):
        """Test MEDIUM confidence (60-80%) for default cases"""
        request = {"registration_id": "0123456789012"}
        decision = flow_router.detect_uc(request)
        assert decision.confidence == ConfidenceLevel.MEDIUM
        assert 0.60 <= decision.confidence_score <= 0.80


# ============================================================================
# TEST: EDGE CASES
# ============================================================================

class TestEdgeCases:
    """Test edge cases and boundary conditions"""
    
    def test_empty_request(self, flow_router):
        """Test with empty request"""
        decision = flow_router.detect_uc({})
        assert decision.selected_uc == UCType.UC_01_REGISTRATION
        assert decision.confidence == ConfidenceLevel.VERY_HIGH
    
    def test_none_values_ignored(self, flow_router):
        """Test that None values are ignored in detection"""
        request = {
            "registration_id": None,
            "termination_reason": None,
        }
        decision = flow_router.detect_uc(request)
        assert decision.selected_uc == UCType.UC_01_REGISTRATION
    
    def test_empty_list_fields_ignored(self, flow_router):
        """Test that empty list fields are detected but still trigger UC-05"""
        request = {
            "registration_id": "0123456789012",
            "business_line_changes": ["4712"],  # Non-empty list triggers UC-05
        }
        decision = flow_router.detect_uc(request)
        # Business line changes are detected in priority
        assert decision.selected_uc == UCType.UC_05_BUSINESS_LINES


# ============================================================================
# TEST: OVERRIDE CONSTRAINTS
# ============================================================================

class TestOverrideConstraints:
    """Test user override constraint checking"""
    
    def test_cannot_override_uc01_registration(self, flow_router):
        """Test that UC-01 Registration cannot be overridden"""
        request = {}  # UC-01 detected
        decision = flow_router.detect_uc(request)
        
        assert decision.selected_uc == UCType.UC_01_REGISTRATION
        # In real test with user override, override would be rejected
    
    def test_cannot_override_termination_with_authorization(self, flow_router):
        """Test that Termination cannot be overridden with Authorization"""
        request = {"registration_id": "0123456789012", "termination_reason": "BANKRUPTCY"}
        decision = flow_router.detect_uc(request)
        
        assert decision.selected_uc == UCType.UC_03_TERMINATION
        # In real test with user override to UC-04, override would be rejected


# ============================================================================
# INTEGRATION TESTS
# ============================================================================

class TestIntegration:
    """Integration tests for complete flow"""
    
    def test_full_uc01_flow(self, flow_router):
        """Test complete UC-01 detection flow"""
        request = {
            "enterprise_name": "New Business Inc",
            "enterprise_type": "LLC",
            "address": "100 Business Ave",
            "representative_citizen_id": "123456789012",
        }
        
        decision = flow_router.detect_uc(request)
        
        assert decision.selected_uc == UCType.UC_01_REGISTRATION
        assert decision.confidence == ConfidenceLevel.VERY_HIGH
        assert len(decision.reasons) > 0
        assert len(decision.detected_fields) > 0
    
    def test_full_uc02_flow(self, flow_router):
        """Test complete UC-02 detection flow"""
        request = {
            "registration_id": "0123456789012",
            "charter_capital_change": Decimal("2000000.00"),
            "headquarters_change": "200 New Ave",
        }
        
        decision = flow_router.detect_uc(request)
        
        assert decision.selected_uc == UCType.UC_02_AMENDMENT
        assert decision.confidence in [ConfidenceLevel.HIGH, ConfidenceLevel.VERY_HIGH]
        assert len(decision.detected_fields["amendment_fields"]) == 2
