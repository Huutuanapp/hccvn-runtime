# ============================================
# File: hccvn-runtime/services/business-licensing-service/tests/test_rule_registry.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pytest, datetime, app.services.ai.rules
# Imports (VI): pytest, datetime, app.services.ai.rules
# Functions (EN): none
# Functions (VI): none
# Classes (EN): TestRuleVersion, TestRuleRegistry, TestRuleSetV1, TestRuleSetV2, TestRuleVersioningIntegration
# Classes (VI): TestRuleVersion, TestRuleRegistry, TestRuleSetV1, TestRuleSetV2, TestRuleVersioningIntegration
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: tests/test_rule_registry.py
Purpose: Comprehensive tests for rule versioning and registry
EN: Tests for rule versioning infrastructure
VI: Các bài kiểm tra cho cơ sở hạ tầng phiên bản hóa quy tắc

Test Coverage:
- Rule version enumeration and metadata
- Rule registry registration and retrieval
- Rule resolution (version selection)
- Version comparison and validation
- Backward compatibility with V1 rules
"""

import pytest
from datetime import datetime, timedelta

from app.services.ai.rules import (
    RuleVersion,
    RuleVersionInfo,
    KNOWN_RULE_VERSIONS,
    DEFAULT_RULE_VERSION,
    get_version_info,
    list_active_versions,
    get_latest_version,
    compare_versions,
    RuleSet,
    RuleRegistry,
    get_rule_registry,
    reset_rule_registry,
    RuleSetV1_2024,
    RuleSetV2_2025,
)


# ========== RULE VERSION TESTS ==========

class TestRuleVersion:
    """Tests for RuleVersion enum and version management"""
    
    def test_rule_version_enum_values(self):
        """Test that RuleVersion enum has expected values"""
        assert hasattr(RuleVersion, "V1_2024")
        assert hasattr(RuleVersion, "V2_2025")
        assert len(RuleVersion) >= 2
    
    def test_rule_version_info_immutable(self):
        """Test that RuleVersionInfo is immutable"""
        info = get_version_info(RuleVersion.V1_2024)
        assert info is not None
        
        # Attempt to modify should raise error
        with pytest.raises(AttributeError):
            info.major = 999
    
    def test_get_version_info(self):
        """Test retrieving version information"""
        info_v1 = get_version_info(RuleVersion.V1_2024)
        assert info_v1 is not None
        assert info_v1.version == RuleVersion.V1_2024
        assert info_v1.major >= 1
        assert info_v1.minor >= 0
        assert isinstance(info_v1.effective_date, datetime)
    
    def test_version_is_active(self):
        """Test version active status"""
        info_v1 = get_version_info(RuleVersion.V1_2024)
        assert info_v1.is_active() is True
        
        info_v2 = get_version_info(RuleVersion.V2_2025)
        # V2 should be active or future-scheduled
        assert info_v2.is_active() or info_v2.effective_date > datetime.now()
    
    def test_list_active_versions(self):
        """Test listing active rule versions"""
        active = list_active_versions()
        assert len(active) >= 1
        assert all(info.is_active() for info in active)
    
    def test_get_latest_version(self):
        """Test getting the latest rule version"""
        latest = get_latest_version()
        assert latest is not None
        assert isinstance(latest, RuleVersion)
        info = get_version_info(latest)
        assert info is not None
        assert info.is_active() or info.effective_date <= datetime.now()
    
    def test_compare_versions(self):
        """Test version comparison"""
        # Compare two rule versions
        comparison = compare_versions(RuleVersion.V1_2024, RuleVersion.V2_2025)
        assert comparison < 0  # V1 < V2
        
        # Same version should equal
        same = compare_versions(RuleVersion.V1_2024, RuleVersion.V1_2024)
        assert same == 0
        
        # V2 > V1
        reverse = compare_versions(RuleVersion.V2_2025, RuleVersion.V1_2024)
        assert reverse > 0
    
    def test_known_rule_versions_registry(self):
        """Test KNOWN_RULE_VERSIONS registry"""
        assert len(KNOWN_RULE_VERSIONS) >= 2
        assert RuleVersion.V1_2024 in KNOWN_RULE_VERSIONS
        assert RuleVersion.V2_2025 in KNOWN_RULE_VERSIONS


# ========== RULE REGISTRY TESTS ==========

class TestRuleRegistry:
    """Tests for RuleRegistry pattern and rule management"""
    
    def setup_method(self):
        """Reset registry before each test"""
        reset_rule_registry()
    
    def test_registry_singleton_pattern(self):
        """Test that get_rule_registry returns same instance"""
        registry1 = get_rule_registry()
        registry2 = get_rule_registry()
        assert registry1 is registry2
    
    def test_register_rules(self):
        """Test registering rule sets"""
        registry = get_rule_registry()
        rule_v1 = RuleSetV1_2024()
        
        registry.register_rules(rule_v1)
        assert registry.is_version_available(RuleVersion.V1_2024) is True
    
    def test_get_rules(self):
        """Test retrieving registered rules"""
        registry = get_rule_registry()
        rule_v1 = RuleSetV1_2024()
        registry.register_rules(rule_v1)
        
        retrieved = registry.get_rules(RuleVersion.V1_2024)
        assert retrieved is rule_v1
        assert retrieved.version == RuleVersion.V1_2024
    
    def test_get_rules_nonexistent(self):
        """Test getting rules for version that doesn't exist"""
        registry = get_rule_registry()
        
        # Should raise ValueError when trying to get unregistered version
        with pytest.raises(ValueError):
            registry.get_rules(RuleVersion.V1_2024)
    
    def test_list_available_versions(self):
        """Test listing available rule versions"""
        registry = get_rule_registry()
        rule_v1 = RuleSetV1_2024()
        rule_v2 = RuleSetV2_2025()
        
        registry.register_rules(rule_v1)
        registry.register_rules(rule_v2)
        
        available = registry.list_available_versions()
        assert RuleVersion.V1_2024 in available
        assert RuleVersion.V2_2025 in available
    
    def test_set_default_version(self):
        """Test setting default rule version"""
        registry = get_rule_registry()
        rule_v1 = RuleSetV1_2024()
        registry.register_rules(rule_v1)
        
        registry.set_default_version(RuleVersion.V1_2024)
        default = registry.get_default_version()
        assert default == RuleVersion.V1_2024
    
    def test_reset_registry(self):
        """Test resetting the registry"""
        registry = get_rule_registry()
        rule_v1 = RuleSetV1_2024()
        registry.register_rules(rule_v1)
        
        assert registry.is_version_available(RuleVersion.V1_2024) is True
        
        reset_rule_registry()
        registry2 = get_rule_registry()
        assert registry2.is_version_available(RuleVersion.V1_2024) is False


# ========== RULE SET V1 TESTS ==========

class TestRuleSetV1:
    """Tests for RuleSetV1_2024 implementation"""
    
    def test_v1_version_attribute(self):
        """Test that V1 has correct version"""
        rule = RuleSetV1_2024()
        assert rule.version == RuleVersion.V1_2024
    
    def test_v1_detect_uc_01_registration(self):
        """Test UC-01 detection (new registration)"""
        rule = RuleSetV1_2024()
        request_data = {}
        
        uc_type, confidence, reasons, fields = rule.detect_uc(request_data)
        
        assert uc_type == "UC-01"
        assert confidence == 0.98
        assert "registration_id" in str(reasons).lower() or "absent" in str(reasons).lower()
    
    def test_v1_detect_uc_02_amendment(self):
        """Test UC-02 detection (amendment)"""
        rule = RuleSetV1_2024()
        request_data = {
            "registration_id": "REG123456789",
            "charter_capital_change": 1000000,
        }
        
        uc_type, confidence, reasons, fields = rule.detect_uc(request_data)
        
        assert uc_type == "UC-02"
        assert confidence == 0.97
        assert "amendment" in str(reasons).lower()
        assert "charter_capital_change" in fields.get("amendment_fields", [])
    
    def test_v1_detect_uc_03_termination(self):
        """Test UC-03 detection (termination)"""
        rule = RuleSetV1_2024()
        request_data = {
            "registration_id": "REG123456789",
            "termination_reason": "VOLUNTARY_DISSOLUTION",
        }
        
        uc_type, confidence, reasons, fields = rule.detect_uc(request_data)
        
        assert uc_type == "UC-03"
        assert confidence == 0.96
        assert "termination" in str(reasons).lower()
    
    def test_v1_detect_uc_04_authorization(self):
        """Test UC-04 detection (authorization)"""
        rule = RuleSetV1_2024()
        request_data = {
            "registration_id": "REG123456789",
            "authorization_scope": "FULL_AUTHORITY",
        }
        
        uc_type, confidence, reasons, fields = rule.detect_uc(request_data)
        
        assert uc_type == "UC-04"
        assert confidence == 0.95
        assert "authorization" in str(reasons).lower()
    
    def test_v1_detect_uc_05_business_lines(self):
        """Test UC-05 detection (business line changes)"""
        rule = RuleSetV1_2024()
        request_data = {
            "registration_id": "REG123456789",
            "business_line_changes": ["RET", "WHS"],
        }
        
        uc_type, confidence, reasons, fields = rule.detect_uc(request_data)
        
        assert uc_type == "UC-05"
        assert confidence == 0.94
        assert "business_line" in str(reasons).lower()
    
    def test_v1_detect_uc_02_default(self):
        """Test default UC-02 for registration_id only"""
        rule = RuleSetV1_2024()
        request_data = {
            "registration_id": "REG123456789",
        }
        
        uc_type, confidence, reasons, fields = rule.detect_uc(request_data)
        
        assert uc_type == "UC-02"
        assert confidence == 0.65
        assert "default" in str(reasons).lower()
    
    def test_v1_get_amendment_fields(self):
        """Test getting amendment field indicators"""
        rule = RuleSetV1_2024()
        fields = rule.get_amendment_fields()
        
        assert isinstance(fields, set)
        assert len(fields) >= 10
        assert "charter_capital_change" in fields
        assert "headquarters_change" in fields
    
    def test_v1_get_termination_reasons(self):
        """Test getting termination reason options"""
        rule = RuleSetV1_2024()
        reasons = rule.get_termination_reasons()
        
        assert isinstance(reasons, set)
        assert "BANKRUPTCY" in reasons
        assert "VOLUNTARY_DISSOLUTION" in reasons
    
    def test_v1_get_authorization_scopes(self):
        """Test getting authorization scope options"""
        rule = RuleSetV1_2024()
        scopes = rule.get_authorization_scopes()
        
        assert isinstance(scopes, set)
        assert "FULL_AUTHORITY" in scopes
        assert "LIMITED_AUTHORITY" in scopes


# ========== RULE SET V2 TESTS ==========

class TestRuleSetV2:
    """Tests for RuleSetV2_2025 implementation"""
    
    def test_v2_version_attribute(self):
        """Test that V2 has correct version"""
        rule = RuleSetV2_2025()
        assert rule.version == RuleVersion.V2_2025
    
    def test_v2_detect_uc_06_resumption_new(self):
        """Test UC-06 detection (resumption) - V2 new"""
        rule = RuleSetV2_2025()
        request_data = {
            "registration_id": "REG123456789",
            "suspension_lift_request": True,
        }
        
        uc_type, confidence, reasons, fields = rule.detect_uc(request_data)
        
        assert uc_type == "UC-06"
        assert confidence == 0.96
        assert "resumption" in str(reasons).lower()
    
    def test_v2_detect_uc_07_suspension_new(self):
        """Test UC-07 detection (suspension) - V2 new"""
        rule = RuleSetV2_2025()
        request_data = {
            "registration_id": "REG123456789",
            "suspension_type": "TEMPORARY",
        }
        
        uc_type, confidence, reasons, fields = rule.detect_uc(request_data)
        
        assert uc_type == "UC-07"
        assert confidence == 0.95
        assert "suspension" in str(reasons).lower()
    
    def test_v2_maintains_v1_rules(self):
        """Test that V2 still detects V1 UCs correctly"""
        rule = RuleSetV2_2025()
        
        # UC-01: registration_id missing
        uc_type, _, _, _ = rule.detect_uc({})
        assert uc_type == "UC-01"
        
        # UC-02: amendment
        uc_type, _, _, _ = rule.detect_uc({
            "registration_id": "REG123",
            "charter_capital_change": 500,
        })
        assert uc_type == "UC-02"
        
        # UC-03: termination
        uc_type, _, _, _ = rule.detect_uc({
            "registration_id": "REG123",
            "termination_reason": "BANKRUPTCY",
        })
        assert uc_type == "UC-03"
    
    def test_v2_has_new_methods(self):
        """Test that V2 has new methods for new UCs"""
        rule = RuleSetV2_2025()
        
        suspension = rule.get_suspension_indicators()
        assert isinstance(suspension, set)
        assert len(suspension) > 0
        
        resumption = rule.get_resumption_indicators()
        assert isinstance(resumption, set)
        assert len(resumption) > 0
    
    def test_v2_priority_order(self):
        """Test that V2 follows priority order (new UCs before termination)"""
        rule = RuleSetV2_2025()
        
        # Resumption should be detected before termination
        # (if both fields somehow present)
        request_data = {
            "registration_id": "REG123",
            "suspension_lift_request": True,
            "termination_reason": "VOLUNTARY_DISSOLUTION",
        }
        
        uc_type, _, _, _ = rule.detect_uc(request_data)
        # Should detect resumption (UC-06) before termination (UC-03)
        assert uc_type == "UC-06"


# ========== INTEGRATION TESTS ==========

class TestRuleVersioningIntegration:
    """Integration tests for the full versioning system"""
    
    def setup_method(self):
        """Reset registry before each test"""
        reset_rule_registry()
    
    def test_full_version_registration_flow(self):
        """Test complete flow: register versions, set default, retrieve"""
        registry = get_rule_registry()
        rule_v1 = RuleSetV1_2024()
        rule_v2 = RuleSetV2_2025()
        
        # Register both versions
        registry.register_rules(rule_v1)
        registry.register_rules(rule_v2)
        
        # Set V2 as default
        registry.set_default_version(RuleVersion.V2_2025)
        
        # Verify we can get each version
        assert registry.get_rules(RuleVersion.V1_2024) is rule_v1
        assert registry.get_rules(RuleVersion.V2_2025) is rule_v2
        assert registry.get_default_version() == RuleVersion.V2_2025
    
    def test_detect_with_version_routing(self):
        """Test that different versions detect UCs correctly"""
        registry = get_rule_registry()
        rule_v1 = RuleSetV1_2024()
        rule_v2 = RuleSetV2_2025()
        
        registry.register_rules(rule_v1)
        registry.register_rules(rule_v2)
        
        # Test data for resumption (only in V2)
        request_data = {
            "registration_id": "REG123",
            "suspension_lift_request": True,
        }
        
        # V1 should detect as default UC (amendment/termination fallback)
        v1_rule = registry.get_rules(RuleVersion.V1_2024)
        uc_type_v1, _, _, _ = v1_rule.detect_uc(request_data)
        
        # V2 should detect as UC-06 (resumption)
        v2_rule = registry.get_rules(RuleVersion.V2_2025)
        uc_type_v2, _, _, _ = v2_rule.detect_uc(request_data)
        
        assert uc_type_v1 == "UC-02"  # V1 defaults to UC-02
        assert uc_type_v2 == "UC-06"  # V2 detects UC-06


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
