# ============================================
# File: hccvn-runtime/services/business-licensing-service/tests/test_validators_reg2025.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pytest, datetime, unittest.mock, sys, app.core.validators
# Imports (VI): pytest, datetime, unittest.mock, sys, app.core.validators
# Functions (EN): none
# Functions (VI): none
# Classes (EN): TestElectronicAuthenticationValidator, TestBeneficialOwnerValidator, TestBusinessLineValidator, TestTerminationReasonValidator, TestValidationRegistry
# Classes (VI): TestElectronicAuthenticationValidator, TestBeneficialOwnerValidator, TestBusinessLineValidator, TestTerminationReasonValidator, TestValidationRegistry
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/tests/test_validators_reg2025.py
Purpose: Unit tests for REG-2025 validation rules (VAL-025 through VAL-030)
EN: Comprehensive test coverage for electronic auth, beneficial owners, business lines, and termination
VI: Kiểm thử toàn diện các quy tắc xác thực mới từ Decree 168/2025

CRITICAL: Tests verify:
1. All validators work correctly
2. Backward compatibility is maintained (optional fields don't break existing flows)
3. No breaking changes introduced
"""

import pytest
from datetime import datetime
from unittest.mock import patch, MagicMock

# Import validators
import sys
sys.path.insert(0, "d:\\HCCVN-AI\\services\\business-licensing-service")

from app.core.validators import (
    ElectronicAuthenticationValidator,
    BeneficialOwnerValidator,
    BusinessLineValidator,
    TerminationReasonValidator,
    ValidationRegistry,
    AuthenticationMethod,
    ControlMethod,
    SubmissionMethod,
    TerminationReason,
)


# ============================================================================
# TEST: VAL-025 Electronic Authentication Validator
# ============================================================================

class TestElectronicAuthenticationValidator:
    """Test suite for VAL-025: Electronic Authentication"""

    @pytest.fixture
    def validator(self):
        return ElectronicAuthenticationValidator()

    def test_paper_submission_no_auth_required(self, validator):
        """Backward compatibility: Paper submission should not require authentication"""
        result = validator.validate(
            submission_method=SubmissionMethod.PAPER.value,
            authentication_method=None,
            authentication_token=None,
            applicant_citizen_id="123456789012",
            applicant_full_name="Nguyen Van A",
            applicant_date_of_birth="1990-01-01",
        )
        assert result["valid"] is True
        assert result["error_code"] is None
        assert result["message"] == "Paper submission - authentication not required"

    def test_electronic_submission_missing_auth_method(self, validator):
        """Electronic submission missing authentication_method should fail"""
        result = validator.validate(
            submission_method=SubmissionMethod.ELECTRONIC.value,
            authentication_method=None,
            authentication_token="dummy_token",
            applicant_citizen_id="123456789012",
            applicant_full_name="Nguyen Van A",
            applicant_date_of_birth="1990-01-01",
        )
        assert result["valid"] is False
        assert result["error_code"] == "VAL_AUTH_REQUIRED"

    def test_electronic_submission_invalid_auth_method(self, validator):
        """Invalid authentication_method should fail"""
        result = validator.validate(
            submission_method=SubmissionMethod.ELECTRONIC.value,
            authentication_method="INVALID_METHOD",
            authentication_token="dummy_token",
            applicant_citizen_id="123456789012",
            applicant_full_name="Nguyen Van A",
            applicant_date_of_birth="1990-01-01",
        )
        assert result["valid"] is False
        assert result["error_code"] == "VAL_AUTH_INVALID"

    def test_electronic_submission_missing_token(self, validator):
        """Electronic submission missing token should fail"""
        result = validator.validate(
            submission_method=SubmissionMethod.ELECTRONIC.value,
            authentication_method=AuthenticationMethod.BIOMETRIC.value,
            authentication_token=None,
            applicant_citizen_id="123456789012",
            applicant_full_name="Nguyen Van A",
            applicant_date_of_birth="1990-01-01",
        )
        assert result["valid"] is False
        assert result["error_code"] == "VAL_AUTH_REQUIRED"

    def test_electronic_submission_invalid_token(self, validator):
        """Invalid/malformed JWT token should fail"""
        result = validator.validate(
            submission_method=SubmissionMethod.ELECTRONIC.value,
            authentication_method=AuthenticationMethod.BIOMETRIC.value,
            authentication_token="invalid.jwt.token",
            applicant_citizen_id="123456789012",
            applicant_full_name="Nguyen Van A",
            applicant_date_of_birth="1990-01-01",
        )
        assert result["valid"] is False
        assert result["error_code"] == "VAL_AUTH_INVALID"


# ============================================================================
# TEST: VAL-026 Beneficial Owner Validator
# ============================================================================

class TestBeneficialOwnerValidator:
    """Test suite for VAL-026: Beneficial Owner Disclosure"""

    @pytest.fixture
    def validator(self):
        return BeneficialOwnerValidator()

    def test_no_beneficial_owner_required_low_ownership(self, validator):
        """Backward compatibility: Low ownership (<25%) doesn't require disclosure"""
        result = validator.validate(
            beneficial_owners=None,
            ownership_trigger=False,
        )
        assert result["valid"] is True
        assert result["message"] == "Beneficial owner disclosure not required (ownership < 25%)"

    def test_beneficial_owner_required_high_ownership(self, validator):
        """High ownership (>=25%) without beneficial owners should fail"""
        result = validator.validate(
            beneficial_owners=None,
            ownership_trigger=True,
        )
        assert result["valid"] is False
        assert result["error_code"] == "VAL_BENEFICIAL_OWNER_REQUIRED"

    def test_single_beneficial_owner_valid(self, validator):
        """Valid beneficial owner record should pass"""
        result = validator.validate(
            beneficial_owners=[
                {
                    "citizen_id": "123456789012",
                    "full_name": "Nguyen Van A",
                    "date_of_birth": "1990-01-01",
                    "nationality": "VNM",
                    "residential_address": "123 Main Street, Hanoi",
                    "ownership_percentage": 50.0,
                    "control_method": ControlMethod.EQUITY.value,
                }
            ],
            ownership_trigger=True,
        )
        assert result["valid"] is True
        assert len(result["validated_owners"]) == 1

    def test_beneficial_owner_below_minimum_threshold(self, validator):
        """Beneficial owner below 25% threshold should fail"""
        result = validator.validate(
            beneficial_owners=[
                {
                    "citizen_id": "123456789012",
                    "full_name": "Nguyen Van A",
                    "date_of_birth": "1990-01-01",
                    "nationality": "VNM",
                    "residential_address": "123 Main Street, Hanoi",
                    "ownership_percentage": 20.0,  # Below 25%
                    "control_method": ControlMethod.EQUITY.value,
                }
            ],
            ownership_trigger=True,
        )
        assert result["valid"] is False
        assert result["error_code"] == "VAL_BENEFICIAL_OWNER_INVALID"

    def test_duplicate_citizen_id_should_fail(self, validator):
        """Duplicate citizen IDs should fail"""
        result = validator.validate(
            beneficial_owners=[
                {
                    "citizen_id": "123456789012",
                    "full_name": "Nguyen Van A",
                    "date_of_birth": "1990-01-01",
                    "nationality": "VNM",
                    "residential_address": "123 Main Street, Hanoi",
                    "ownership_percentage": 30.0,
                    "control_method": ControlMethod.EQUITY.value,
                },
                {
                    "citizen_id": "123456789012",  # Duplicate!
                    "full_name": "Nguyen Van B",
                    "date_of_birth": "1990-02-01",
                    "nationality": "VNM",
                    "residential_address": "456 Side Street, Hanoi",
                    "ownership_percentage": 35.0,
                    "control_method": ControlMethod.VOTING_RIGHTS.value,
                },
            ],
            ownership_trigger=True,
        )
        assert result["valid"] is False
        assert result["error_code"] == "VAL_BENEFICIAL_OWNER_INVALID"

    def test_total_ownership_exceeds_100_percent(self, validator):
        """Total ownership > 100% should fail"""
        result = validator.validate(
            beneficial_owners=[
                {
                    "citizen_id": "123456789012",
                    "full_name": "Nguyen Van A",
                    "date_of_birth": "1990-01-01",
                    "nationality": "VNM",
                    "residential_address": "123 Main Street, Hanoi",
                    "ownership_percentage": 60.0,
                    "control_method": ControlMethod.EQUITY.value,
                },
                {
                    "citizen_id": "223456789012",
                    "full_name": "Nguyen Van B",
                    "date_of_birth": "1990-02-01",
                    "nationality": "VNM",
                    "residential_address": "456 Side Street, Hanoi",
                    "ownership_percentage": 50.0,
                    "control_method": ControlMethod.VOTING_RIGHTS.value,
                },
            ],
            ownership_trigger=True,
        )
        assert result["valid"] is False
        assert result["error_code"] == "VAL_BENEFICIAL_OWNER_INVALID"

    def test_multiple_beneficial_owners_valid(self, validator):
        """Multiple valid beneficial owners should pass"""
        result = validator.validate(
            beneficial_owners=[
                {
                    "citizen_id": "123456789012",
                    "full_name": "Nguyen Van A",
                    "date_of_birth": "1990-01-01",
                    "nationality": "VNM",
                    "residential_address": "123 Main Street, Hanoi",
                    "ownership_percentage": 30.0,
                    "control_method": ControlMethod.EQUITY.value,
                },
                {
                    "citizen_id": "223456789012",
                    "full_name": "Nguyen Van B",
                    "date_of_birth": "1990-02-01",
                    "nationality": "VNM",
                    "residential_address": "456 Side Street, Hanoi",
                    "ownership_percentage": 40.0,
                    "control_method": ControlMethod.VOTING_RIGHTS.value,
                },
                {
                    "citizen_id": "323456789012",
                    "full_name": "Tran Thi C",
                    "date_of_birth": "1990-03-01",
                    "nationality": "VNM",
                    "residential_address": "789 Main Road, Hanoi",
                    "ownership_percentage": 30.0,
                    "control_method": ControlMethod.BOARD_APPOINTMENT.value,
                },
            ],
            ownership_trigger=True,
        )
        assert result["valid"] is True
        assert len(result["validated_owners"]) == 3

    def test_exceeds_max_beneficial_owners(self, validator):
        """More than 20 beneficial owners should fail"""
        owners = []
        for i in range(21):
            owners.append({
                "citizen_id": f"{100000000000 + i}",
                "full_name": f"Owner {i}",
                "date_of_birth": "1990-01-01",
                "nationality": "VNM",
                "residential_address": f"{i} Street",
                "ownership_percentage": 4.76,  # 21 * 4.76 ≈ 100%
                "control_method": ControlMethod.EQUITY.value,
            })
        result = validator.validate(
            beneficial_owners=owners,
            ownership_trigger=True,
        )
        assert result["valid"] is False
        assert result["error_code"] == "VAL_BENEFICIAL_OWNER_INVALID"


# ============================================================================
# TEST: VAL-027 Business Line Validator
# ============================================================================

class TestBusinessLineValidator:
    """Test suite for VAL-027: Business Line Level 4 Coding"""

    @pytest.fixture
    def validator(self):
        # Initialize with some sample VSIC codes
        sample_codes = ["01100", "31200", "75000", "85100", "95110"]
        return BusinessLineValidator(vsic_2018_codes=sample_codes)

    def test_no_business_lines_should_fail(self, validator):
        """Missing business lines should fail"""
        result = validator.validate(business_lines=None)
        assert result["valid"] is False
        assert result["error_code"] == "VAL_BUSINESS_LINE_REQUIRED"

    def test_valid_level_4_code(self, validator):
        """Valid 5-digit VSIC Level 4 code should pass"""
        result = validator.validate(
            business_lines=[
                {
                    "code": "01100",
                    "name": "Crop and animal production",
                }
            ]
        )
        assert result["valid"] is True
        assert result["has_level_3_legacy"] is False

    def test_backward_compatibility_level_3_code(self, validator):
        """4-digit Level 3 legacy code should still work (backward compatibility)"""
        result = validator.validate(
            business_lines=[
                {
                    "code": "0110",  # 4-digit Level 3
                    "name": "Crop production",
                }
            ]
        )
        assert result["valid"] is True
        assert result["has_level_3_legacy"] is True

    def test_invalid_code_length(self, validator):
        """Code with wrong length (not 4 or 5 digits) should fail"""
        result = validator.validate(
            business_lines=[
                {
                    "code": "011",  # 3 digits - invalid
                    "name": "Crop",
                }
            ]
        )
        assert result["valid"] is False
        assert result["error_code"] == "VAL_BUSINESS_LINE_CODE_INVALID"

    def test_non_numeric_code(self, validator):
        """Non-numeric code should fail"""
        result = validator.validate(
            business_lines=[
                {
                    "code": "0110A",  # Contains letter
                    "name": "Crop",
                }
            ]
        )
        assert result["valid"] is False
        assert result["error_code"] == "VAL_BUSINESS_LINE_CODE_INVALID"

    def test_multiple_business_lines(self, validator):
        """Multiple business lines with primary and secondary should work"""
        result = validator.validate(
            business_lines=[
                {
                    "code": "01100",  # Primary (Level 4)
                    "name": "Crop and animal production",
                },
                {
                    "code": "31200",  # Secondary (Level 4)
                    "name": "Furniture manufacturing",
                },
                {
                    "code": "0110",   # Tertiary (Level 3 legacy)
                    "name": "Crop production",
                },
            ]
        )
        assert result["valid"] is True
        assert result["has_level_3_legacy"] is True
        assert len(result["validated_lines"]) == 3

    def test_exceeds_max_business_lines(self, validator):
        """More than 30 business lines should fail"""
        lines = []
        for i in range(31):
            lines.append({
                "code": f"{1000 + i}",
                "name": f"Business line {i}",
            })
        result = validator.validate(business_lines=lines)
        assert result["valid"] is False
        assert result["error_code"] == "VAL_BUSINESS_LINE_INVALID"


# ============================================================================
# TEST: VAL-028 Termination Reason Validator
# ============================================================================

class TestTerminationReasonValidator:
    """Test suite for VAL-028: Termination Reason Classification"""

    @pytest.fixture
    def validator(self):
        return TerminationReasonValidator()

    def test_missing_termination_reason(self, validator):
        """Missing termination reason should fail"""
        result = validator.validate(
            termination_reason=None,
            termination_details=None,
        )
        assert result["valid"] is False
        assert result["error_code"] == "VAL_TERMINATION_REASON_REQUIRED"

    def test_invalid_termination_reason(self, validator):
        """Invalid termination reason should fail"""
        result = validator.validate(
            termination_reason="INVALID_REASON",
            termination_details=None,
        )
        assert result["valid"] is False
        assert result["error_code"] == "VAL_TERMINATION_REASON_INVALID"

    def test_voluntary_dissolution_valid(self, validator):
        """Valid voluntary dissolution should pass"""
        result = validator.validate(
            termination_reason=TerminationReason.VOLUNTARY_DISSOLUTION.value,
            termination_details={
                "termination_reason_detail": "Enterprise closed due to business decision",
            },
        )
        assert result["valid"] is True
        assert "TAX_CLEARANCE_CERTIFICATE" in result["required_documents"]

    def test_bankruptcy_requires_court_details(self, validator):
        """Bankruptcy reason requires court details"""
        result = validator.validate(
            termination_reason=TerminationReason.BANKRUPTCY.value,
            termination_details={},  # Missing court details
        )
        assert result["valid"] is False
        assert result["error_code"] == "VAL_TERMINATION_REASON_INVALID"

    def test_bankruptcy_with_court_details(self, validator):
        """Bankruptcy with court details should pass"""
        result = validator.validate(
            termination_reason=TerminationReason.BANKRUPTCY.value,
            termination_details={
                "bankruptcy_court_case_number": "2025-001-BK",
                "bankruptcy_court_location": "Hanoi People's Court",
            },
        )
        assert result["valid"] is True
        assert "BANKRUPTCY_COURT_ORDER" in result["required_documents"]

    def test_merger_acquisition_requires_details(self, validator):
        """Merger requires acquiring entity details"""
        result = validator.validate(
            termination_reason=TerminationReason.MERGER_ACQUISITION.value,
            termination_details={
                "merger_acquirer_entity_id": "0123456789012",
                "merger_acquirer_entity_name": "Tech Corp Vietnam",
            },
        )
        assert result["valid"] is True
        assert "MERGER_AGREEMENT" in result["required_documents"]

    def test_other_reason_requires_detail(self, validator):
        """OTHER reason requires detailed explanation (>= 50 chars)"""
        result = validator.validate(
            termination_reason=TerminationReason.OTHER.value,
            termination_details={
                "termination_reason_detail": "Short",  # Too short
            },
        )
        assert result["valid"] is False
        assert result["error_code"] == "VAL_TERMINATION_REASON_INVALID"

    def test_other_reason_with_valid_detail(self, validator):
        """OTHER reason with sufficient detail should pass"""
        result = validator.validate(
            termination_reason=TerminationReason.OTHER.value,
            termination_details={
                "termination_reason_detail": "Enterprise dissolved due to prolonged financial difficulties and market downturn",
            },
        )
        assert result["valid"] is True


# ============================================================================
# TEST: ValidationRegistry (Orchestration)
# ============================================================================

class TestValidationRegistry:
    """Test suite for ValidationRegistry (validates all rules per UC)"""

    @pytest.fixture
    def registry(self):
        return ValidationRegistry()

    def test_uc_01_with_all_validators_passing(self, registry):
        """UC-01 registration with all validators should pass"""
        registry.business_line.vsic_2018_codes = set(["01100", "31200"])

        result = registry.validate_all(
            use_case="UC-01",
            request_data={
                "submission_method": SubmissionMethod.PAPER.value,
                "authentication_method": None,
                "authentication_token": None,
                "applicant_citizen_id": "123456789012",
                "applicant_full_name": "Nguyen Van A",
                "applicant_date_of_birth": "1990-01-01",
                "beneficial_owners_trigger": True,
                "beneficial_owners": [
                    {
                        "citizen_id": "123456789012",
                        "full_name": "Nguyen Van A",
                        "date_of_birth": "1990-01-01",
                        "nationality": "VNM",
                        "residential_address": "123 Main Street, Hanoi",
                        "ownership_percentage": 50.0,
                        "control_method": ControlMethod.EQUITY.value,
                    }
                ],
                "business_lines": [
                    {
                        "code": "01100",
                        "name": "Crop and animal production",
                    }
                ],
            },
        )
        assert result["valid"] is True
        assert len(result["errors"]) == 0

    def test_uc_03_termination_with_all_validators(self, registry):
        """UC-03 termination with validators should pass"""
        result = registry.validate_all(
            use_case="UC-03",
            request_data={
                "submission_method": SubmissionMethod.PAPER.value,
                "termination_reason": TerminationReason.VOLUNTARY_DISSOLUTION.value,
                "termination_details": {
                    "termination_reason_detail": "Enterprise closed",
                },
            },
        )
        assert result["valid"] is True

    def test_uc_01_backward_compatibility(self, registry):
        """UC-01 without beneficial owners should still work (backward compatibility)"""
        registry.business_line.vsic_2018_codes = set(["01100"])

        result = registry.validate_all(
            use_case="UC-01",
            request_data={
                "submission_method": SubmissionMethod.PAPER.value,
                "applicant_citizen_id": "123456789012",
                "applicant_full_name": "Nguyen Van A",
                "applicant_date_of_birth": "1990-01-01",
                "beneficial_owners_trigger": False,
                "beneficial_owners": None,
                "business_lines": [
                    {
                        "code": "01100",
                        "name": "Crop and animal production",
                    }
                ],
            },
        )
        assert result["valid"] is True
        assert len(result["errors"]) == 0


# ============================================================================
# PYTEST ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])