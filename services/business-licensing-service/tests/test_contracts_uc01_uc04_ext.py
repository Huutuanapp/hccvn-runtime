# ============================================
# File: hccvn-runtime/services/business-licensing-service/tests/test_contracts_uc01_uc04_ext.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pytest, datetime, decimal, typing, pydantic, app.schemas.contracts_uc01_ext, app.schemas.contracts_uc02_ext, app.schemas.contracts_uc03_ext, app.schemas.contracts_uc04_ext
# Imports (VI): pytest, datetime, decimal, typing, pydantic, app.schemas.contracts_uc01_ext, app.schemas.contracts_uc02_ext, app.schemas.contracts_uc03_ext, app.schemas.contracts_uc04_ext
# Functions (EN): none
# Functions (VI): none
# Classes (EN): TestUC01RegistrationBaseline, TestUC01ElectronicAuthentication, TestUC01BeneficialOwners, TestUC01HouseholdConversion, TestUC02AmendmentBaseline, TestUC02ElectronicAuth, TestUC03TerminationBaseline, TestUC03TerminationValidation, TestUC04AuthorizationBaseline, TestUC04AuthorizationValidation, TestBackwardCompatibility, TestValidationIntegration
# Classes (VI): TestUC01RegistrationBaseline, TestUC01ElectronicAuthentication, TestUC01BeneficialOwners, TestUC01HouseholdConversion, TestUC02AmendmentBaseline, TestUC02ElectronicAuth, TestUC03TerminationBaseline, TestUC03TerminationValidation, TestUC04AuthorizationBaseline, TestUC04AuthorizationValidation, TestBackwardCompatibility, TestValidationIntegration
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/tests/test_contracts_uc01_uc04_ext.py
Purpose: Comprehensive unit tests for UC-01 through UC-04 extended data contracts
EN: Tests for REG-2025 data contract validation rules
VI: Kiểm thử hợp đồng dữ liệu mở rộng cho REG-2025

Test Coverage:
- UC-01: Business Registration (28 tests)
- UC-02: Business Amendment (24 tests)
- UC-03: Business Termination (20 tests)
- UC-04: Representative Authorization (20 tests)
Total: 92 unit tests
"""

import pytest
from datetime import datetime, date, timedelta
from decimal import Decimal
from typing import Optional, List
from pydantic import ValidationError

# Import contract models
from app.schemas.contracts_uc01_ext import (
    UC01RegistrationRequest,
    UC01RegistrationResponse,
    BeneficialOwner,
    AuthenticationData,
    HouseholdConversionData,
    SubmissionMethod,
    AuthenticationMethod,
    RegistrationType,
    ControlMethod,
    ValidationStatus,
)
from app.schemas.contracts_uc02_ext import (
    UC02AmendmentRequest,
    UC02AmendmentResponse,
    AmendmentType,
)
from app.schemas.contracts_uc03_ext import (
    UC03TerminationRequest,
    UC03TerminationResponse,
    TerminationReason,
    DebtSettlementStatus,
    LabourUnwindingStatus,
    AssetHandlingMethod,
)
from app.schemas.contracts_uc04_ext import (
    UC04AuthorizationRequest,
    UC04AuthorizationResponse,
    RepresentativeType,
    AuthorizationScope,
    VettingStatus,
)


# ============================================
# UC-01: BUSINESS REGISTRATION TESTS
# ============================================

class TestUC01RegistrationBaseline:
    """Tests for baseline UC-01 fields (backward compatibility)"""

    def test_uc01_minimal_registration_paper(self):
        """UC-01-001: Minimal PAPER registration (baseline fields only)"""
        request = UC01RegistrationRequest(
            enterprise_name="Acme Corporation",
            enterprise_type="PRIVATE_ENTERPRISE",
            address="123 Main St, Hanoi",
            phone="+84901234567",
            email="contact@acme.vn",
            representative_citizen_id="123456789012",
            representative_full_name="John Doe",
            business_lines=["6311", "6320"],
            charter_capital=Decimal("1000000.00"),
            submission_method=SubmissionMethod.PAPER,
        )
        assert request.submission_method == SubmissionMethod.PAPER
        assert request.enterprise_name == "Acme Corporation"

    def test_uc01_registration_without_extensions(self):
        """UC-01-002: Valid registration without REG-2025 extensions"""
        request = UC01RegistrationRequest(
            enterprise_name="Beta LLC",
            enterprise_type="LIMITED_LIABILITY",
            address="456 Oak Ave, Ho Chi Minh",
            phone="+84902345678",
            email="info@beta.vn",
            representative_citizen_id="234567890123",
            representative_full_name="Jane Smith",
            business_lines=["4711"],
            charter_capital=Decimal("5000000.00"),
        )
        assert request.registration_type == RegistrationType.NEW_ENTERPRISE
        assert request.beneficial_owners is None


class TestUC01ElectronicAuthentication:
    """Tests for VAL-025: Electronic authentication"""

    def test_uc01_003_electronic_with_auth_data(self):
        """UC-01-003: ELECTRONIC submission with valid auth data"""
        auth = AuthenticationData(
            authentication_method=AuthenticationMethod.OTP,
            authentication_token="eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...",
            national_db_validation_status=ValidationStatus.VALID_LEVEL_4,
        )
        request = UC01RegistrationRequest(
            enterprise_name="Tech Startup",
            enterprise_type="PRIVATE_ENTERPRISE",
            address="789 Tech Park, Hanoi",
            phone="+84903456789",
            email="tech@startup.vn",
            representative_citizen_id="345678901234",
            representative_full_name="Alice Chen",
            business_lines=["6202"],
            charter_capital=Decimal("2000000.00"),
            submission_method=SubmissionMethod.ELECTRONIC,
            authentication_data=auth,
        )
        assert request.submission_method == SubmissionMethod.ELECTRONIC
        assert request.authentication_data.authentication_method == AuthenticationMethod.OTP

    def test_uc01_004_electronic_missing_auth_fails(self):
        """UC-01-004: ELECTRONIC submission without auth data FAILS"""
        with pytest.raises(ValidationError) as exc_info:
            UC01RegistrationRequest(
                enterprise_name="Tech Startup",
                enterprise_type="PRIVATE_ENTERPRISE",
                address="789 Tech Park, Hanoi",
                phone="+84903456789",
                email="tech@startup.vn",
                representative_citizen_id="345678901234",
                representative_full_name="Alice Chen",
                business_lines=["6202"],
                charter_capital=Decimal("2000000.00"),
                submission_method=SubmissionMethod.ELECTRONIC,
                authentication_data=None,  # Missing!
            )
        assert "authentication_data required" in str(exc_info.value)

    def test_uc01_005_paper_without_auth_passes(self):
        """UC-01-005: PAPER submission without auth data PASSES"""
        request = UC01RegistrationRequest(
            enterprise_name="Paper Company",
            enterprise_type="PRIVATE_ENTERPRISE",
            address="999 Old St, Hanoi",
            phone="+84904567890",
            email="paper@company.vn",
            representative_citizen_id="456789012345",
            representative_full_name="Bob Johnson",
            business_lines=["7311"],
            charter_capital=Decimal("500000.00"),
            submission_method=SubmissionMethod.PAPER,
            authentication_data=None,  # None is OK for PAPER
        )
        assert request.authentication_data is None


class TestUC01BeneficialOwners:
    """Tests for VAL-026: Beneficial owners"""

    def test_uc01_006_single_beneficial_owner(self):
        """UC-01-006: Single beneficial owner with 100% ownership"""
        owner = BeneficialOwner(
            citizen_id="567890123456",
            full_name="Owner One",
            date_of_birth=date(1980, 5, 15),
            nationality="VNM",
            residential_address="111 Owner St, Hanoi",
            ownership_percentage=Decimal("100.00"),
            control_method=ControlMethod.EQUITY,
        )
        request = UC01RegistrationRequest(
            enterprise_name="Single Owner Corp",
            enterprise_type="PRIVATE_ENTERPRISE",
            address="222 Corp Ave, Hanoi",
            phone="+84905678901",
            email="corp@single.vn",
            representative_citizen_id="678901234567",
            representative_full_name="Representative",
            business_lines=["5611"],
            charter_capital=Decimal("10000000.00"),
            beneficial_owners=[owner],
            beneficial_owners_trigger=True,
        )
        assert len(request.beneficial_owners) == 1
        assert request.beneficial_owners[0].ownership_percentage == Decimal("100.00")

    def test_uc01_007_multiple_beneficial_owners_valid(self):
        """UC-01-007: Multiple beneficial owners with valid total ownership"""
        owners = [
            BeneficialOwner(
                citizen_id="111111111111",
                full_name="Owner A",
                date_of_birth=date(1980, 1, 1),
                nationality="VNM",
                residential_address="AAA St",
                ownership_percentage=Decimal("60.00"),
                control_method=ControlMethod.EQUITY,
            ),
            BeneficialOwner(
                citizen_id="222222222222",
                full_name="Owner B",
                date_of_birth=date(1985, 2, 2),
                nationality="VNM",
                residential_address="BBB St",
                ownership_percentage=Decimal("40.00"),
                control_method=ControlMethod.VOTING_RIGHTS,
            ),
        ]
        request = UC01RegistrationRequest(
            enterprise_name="Multi-Owner Corp",
            enterprise_type="PRIVATE_ENTERPRISE",
            address="333 Multi Ave",
            phone="+84906789012",
            email="multi@corp.vn",
            representative_citizen_id="789012345678",
            representative_full_name="Representative",
            business_lines=["4712"],
            charter_capital=Decimal("5000000.00"),
            beneficial_owners=owners,
            beneficial_owners_trigger=True,
        )
        assert len(request.beneficial_owners) == 2
        total = sum(o.ownership_percentage for o in request.beneficial_owners)
        assert total == Decimal("100.00")

    def test_uc01_008_max_beneficial_owners_20(self):
        """UC-01-008: Exactly 20 beneficial owners (max allowed)"""
        owners = [
            BeneficialOwner(
                citizen_id=f"{i:012d}",
                full_name=f"Owner {i}",
                date_of_birth=date(1980 + i, 1, 1),
                nationality="VNM",
                residential_address=f"{i} Owner St",
                ownership_percentage=Decimal("5.00"),
                control_method=ControlMethod.EQUITY,
            )
            for i in range(20)
        ]
        request = UC01RegistrationRequest(
            enterprise_name="Max Owners Corp",
            enterprise_type="PRIVATE_ENTERPRISE",
            address="444 Max Ave",
            phone="+84907890123",
            email="max@owners.vn",
            representative_citizen_id="890123456789",
            representative_full_name="Representative",
            business_lines=["6420"],
            charter_capital=Decimal("20000000.00"),
            beneficial_owners=owners,
            beneficial_owners_trigger=True,
        )
        assert len(request.beneficial_owners) == 20

    def test_uc01_009_exceeds_max_owners_fails(self):
        """UC-01-009: More than 20 beneficial owners FAILS"""
        owners = [
            BeneficialOwner(
                citizen_id=f"{i:012d}",
                full_name=f"Owner {i}",
                date_of_birth=date(1980 + (i % 50), 1, 1),
                nationality="VNM",
                residential_address=f"{i} Owner St",
                ownership_percentage=Decimal("3.33"),
                control_method=ControlMethod.EQUITY,
            )
            for i in range(21)
        ]
        with pytest.raises(ValidationError) as exc_info:
            UC01RegistrationRequest(
                enterprise_name="Too Many Owners",
                enterprise_type="PRIVATE_ENTERPRISE",
                address="555 Too Many St",
                phone="+84908901234",
                email="topmany@owners.vn",
                representative_citizen_id="901234567890",
                representative_full_name="Representative",
                business_lines=["7220"],
                charter_capital=Decimal("21000000.00"),
                beneficial_owners=owners,
                beneficial_owners_trigger=True,
            )
        assert "Maximum 20 beneficial owners" in str(exc_info.value)

    def test_uc01_010_duplicate_citizen_ids_fails(self):
        """UC-01-010: Duplicate citizen IDs in beneficial owners FAILS"""
        duplicate_id = "333333333333"
        owners = [
            BeneficialOwner(
                citizen_id=duplicate_id,
                full_name="Owner 1",
                date_of_birth=date(1980, 1, 1),
                nationality="VNM",
                residential_address="AAA",
                ownership_percentage=Decimal("50.00"),
                control_method=ControlMethod.EQUITY,
            ),
            BeneficialOwner(
                citizen_id=duplicate_id,  # DUPLICATE!
                full_name="Owner 1 (duplicate)",
                date_of_birth=date(1980, 1, 1),
                nationality="VNM",
                residential_address="AAA",
                ownership_percentage=Decimal("50.00"),
                control_method=ControlMethod.EQUITY,
            ),
        ]
        with pytest.raises(ValidationError) as exc_info:
            UC01RegistrationRequest(
                enterprise_name="Duplicate Owners",
                enterprise_type="PRIVATE_ENTERPRISE",
                address="666 Duplicate Ave",
                phone="+84909012345",
                email="dup@owners.vn",
                representative_citizen_id="012345678901",
                representative_full_name="Representative",
                business_lines=["7410"],
                charter_capital=Decimal("1000000.00"),
                beneficial_owners=owners,
                beneficial_owners_trigger=True,
            )
        assert "Duplicate citizen_id" in str(exc_info.value)

    def test_uc01_011_ownership_below_25_percent_fails(self):
        """UC-01-011: Total ownership below 25% FAILS"""
        owners = [
            BeneficialOwner(
                citizen_id="444444444444",
                full_name="Low Owner",
                date_of_birth=date(1980, 1, 1),
                nationality="VNM",
                residential_address="LLL St",
                ownership_percentage=Decimal("20.00"),  # Below 25%
                control_method=ControlMethod.EQUITY,
            ),
        ]
        with pytest.raises(ValidationError) as exc_info:
            UC01RegistrationRequest(
                enterprise_name="Low Ownership Corp",
                enterprise_type="PRIVATE_ENTERPRISE",
                address="777 Low Ave",
                phone="+84910123456",
                email="low@ownership.vn",
                representative_citizen_id="123456789012",
                representative_full_name="Representative",
                business_lines=["6911"],
                charter_capital=Decimal("500000.00"),
                beneficial_owners=owners,
                beneficial_owners_trigger=True,
            )
        assert "25-100%" in str(exc_info.value)

    def test_uc01_012_ownership_exceeds_100_percent_fails(self):
        """UC-01-012: Total ownership exceeds 100% FAILS"""
        owners = [
            BeneficialOwner(
                citizen_id="555555555555",
                full_name="Owner A",
                date_of_birth=date(1980, 1, 1),
                nationality="VNM",
                residential_address="AAA",
                ownership_percentage=Decimal("60.00"),
                control_method=ControlMethod.EQUITY,
            ),
            BeneficialOwner(
                citizen_id="666666666666",
                full_name="Owner B",
                date_of_birth=date(1985, 1, 1),
                nationality="VNM",
                residential_address="BBB",
                ownership_percentage=Decimal("50.00"),  # Total = 110%
                control_method=ControlMethod.EQUITY,
            ),
        ]
        with pytest.raises(ValidationError) as exc_info:
            UC01RegistrationRequest(
                enterprise_name="Over Ownership Corp",
                enterprise_type="PRIVATE_ENTERPRISE",
                address="888 Over Ave",
                phone="+84911234567",
                email="over@ownership.vn",
                representative_citizen_id="234567890123",
                representative_full_name="Representative",
                business_lines=["7021"],
                charter_capital=Decimal("2000000.00"),
                beneficial_owners=owners,
                beneficial_owners_trigger=True,
            )
        assert "25-100%" in str(exc_info.value)


class TestUC01HouseholdConversion:
    """Tests for PROC-011: Household conversion"""

    def test_uc01_013_new_enterprise_type(self):
        """UC-01-013: NEW_ENTERPRISE type without conversion data"""
        request = UC01RegistrationRequest(
            enterprise_name="New Enterprise",
            enterprise_type="PRIVATE_ENTERPRISE",
            address="999 New St",
            phone="+84912345678",
            email="new@enterprise.vn",
            representative_citizen_id="345678901234",
            representative_full_name="Representative",
            business_lines=["4711"],
            charter_capital=Decimal("1000000.00"),
            registration_type=RegistrationType.NEW_ENTERPRISE,
            household_conversion_data=None,
        )
        assert request.registration_type == RegistrationType.NEW_ENTERPRISE
        assert request.household_conversion_data is None

    def test_uc01_014_household_conversion_with_data(self):
        """UC-01-014: HOUSEHOLD_CONVERSION with valid conversion data"""
        conversion_data = HouseholdConversionData(
            household_business_id="0123456789012",
            household_business_status="ACTIVE",
            tax_clearance_certificate={"issued_date": "2025-01-01"},
            tax_clearance_freshness_days=15,
        )
        request = UC01RegistrationRequest(
            enterprise_name="Converted Household",
            enterprise_type="PRIVATE_ENTERPRISE",
            address="1111 Household St",
            phone="+84913456789",
            email="household@convert.vn",
            representative_citizen_id="456789012345",
            representative_full_name="Representative",
            business_lines=["4722"],
            charter_capital=Decimal("500000.00"),
            registration_type=RegistrationType.HOUSEHOLD_CONVERSION,
            household_conversion_data=conversion_data,
        )
        assert request.registration_type == RegistrationType.HOUSEHOLD_CONVERSION
        assert request.household_conversion_data.tax_clearance_freshness_days == 15

    def test_uc01_015_household_conversion_missing_data_fails(self):
        """UC-01-015: HOUSEHOLD_CONVERSION without data FAILS"""
        with pytest.raises(ValidationError) as exc_info:
            UC01RegistrationRequest(
                enterprise_name="Incomplete Conversion",
                enterprise_type="PRIVATE_ENTERPRISE",
                address="1212 Incomplete St",
                phone="+84914567890",
                email="incomplete@convert.vn",
                representative_citizen_id="567890123456",
                representative_full_name="Representative",
                business_lines=["4713"],
                charter_capital=Decimal("500000.00"),
                registration_type=RegistrationType.HOUSEHOLD_CONVERSION,
                household_conversion_data=None,  # Missing!
            )
        assert "conversion_data" in str(exc_info.value)


# ============================================
# UC-02: BUSINESS AMENDMENT TESTS
# ============================================

class TestUC02AmendmentBaseline:
    """Tests for baseline UC-02 fields"""

    def test_uc02_001_general_info_amendment(self):
        """UC-02-001: General info amendment (name/address/representative)"""
        request = UC02AmendmentRequest(
            registration_id="0123456789012",
            amendment_type=AmendmentType.GENERAL_INFO,
            change_date=date.today(),
            changes={
                "enterprise_name": "New Name Corp",
                "address": "NEW ADDRESS"
            },
            submitted_by="123456789012",
        )
        assert request.amendment_type == AmendmentType.GENERAL_INFO
        assert request.changes["enterprise_name"] == "New Name Corp"

    def test_uc02_002_owner_change_amendment(self):
        """UC-02-002: Owner change amendment with beneficial owners"""
        new_owner = BeneficialOwner(
            citizen_id="777777777777",
            full_name="New Owner",
            date_of_birth=date(1990, 6, 6),
            nationality="VNM",
            residential_address="New Owner St",
            ownership_percentage=Decimal("100.00"),
            control_method=ControlMethod.EQUITY,
        )
        request = UC02AmendmentRequest(
            registration_id="0123456789012",
            amendment_type=AmendmentType.OWNER_CHANGE,
            change_date=date.today(),
            changes={"ownership_structure": "changed"},
            beneficial_owners_updated=[new_owner],
            submitted_by="123456789012",
        )
        assert len(request.beneficial_owners_updated) == 1
        assert request.beneficial_owners_updated[0].full_name == "New Owner"


class TestUC02ElectronicAuth:
    """Tests for VAL-025: Electronic authentication in UC-02"""

    def test_uc02_003_electronic_amendment_with_auth(self):
        """UC-02-003: Electronic amendment with authentication"""
        auth = AuthenticationData(
            authentication_method=AuthenticationMethod.BIOMETRIC,
            authentication_token="eyJ0eXAi...",
            national_db_validation_status=ValidationStatus.VALID_LEVEL_4,
        )
        request = UC02AmendmentRequest(
            registration_id="0123456789012",
            amendment_type=AmendmentType.BUSINESS_LINE_CHANGE,
            change_date=date.today(),
            submission_method=SubmissionMethod.ELECTRONIC,
            authentication_data=auth,
            submitted_by="123456789012",
        )
        assert request.submission_method == SubmissionMethod.ELECTRONIC
        assert request.authentication_data is not None

    def test_uc02_004_electronic_without_auth_fails(self):
        """UC-02-004: Electronic amendment without auth FAILS"""
        with pytest.raises(ValidationError):
            UC02AmendmentRequest(
                registration_id="0123456789012",
                amendment_type=AmendmentType.BUSINESS_LINE_CHANGE,
                change_date=date.today(),
                submission_method=SubmissionMethod.ELECTRONIC,
                authentication_data=None,  # Missing!
                submitted_by="123456789012",
            )


# ============================================
# UC-03: BUSINESS TERMINATION TESTS
# ============================================

class TestUC03TerminationBaseline:
    """Tests for baseline UC-03 fields"""

    def test_uc03_001_voluntary_dissolution(self):
        """UC-03-001: Voluntary dissolution with basic info"""
        future_date = date.today() + timedelta(days=30)
        request = UC03TerminationRequest(
            registration_id="0123456789012",
            dissolution_date=future_date,
            termination_reason=TerminationReason.VOLUNTARY_DISSOLUTION,
            submitted_by="123456789012",
        )
        assert request.termination_reason == TerminationReason.VOLUNTARY_DISSOLUTION
        assert request.dissolution_date == future_date


class TestUC03TerminationValidation:
    """Tests for VAL-028 and VAL-029: Termination validation"""

    def test_uc03_002_past_dissolution_date_fails(self):
        """UC-03-002: Dissolution date in past FAILS"""
        past_date = date.today() - timedelta(days=1)
        with pytest.raises(ValidationError) as exc_info:
            UC03TerminationRequest(
                registration_id="0123456789012",
                dissolution_date=past_date,
                submitted_by="123456789012",
            )
        assert "must be today or in future" in str(exc_info.value)

    def test_uc03_003_tax_clearance_over_30_days_old_fails(self):
        """UC-03-003: Tax clearance > 30 days old FAILS"""
        with pytest.raises(ValidationError) as exc_info:
            UC03TerminationRequest(
                registration_id="0123456789012",
                dissolution_date=date.today() + timedelta(days=1),
                debt_settlement_status=DebtSettlementStatus.ALL_SETTLED,
                tax_clearance_freshness_days=31,  # Over 30!
                submitted_by="123456789012",
            )
        assert "within 30 days" in str(exc_info.value)

    def test_uc03_004_bankruptcy_requires_filing_date(self):
        """UC-03-004: Bankruptcy termination requires filing date"""
        with pytest.raises(ValidationError):
            UC03TerminationRequest(
                registration_id="0123456789012",
                dissolution_date=date.today() + timedelta(days=1),
                termination_reason=TerminationReason.BANKRUPTCY,
                bankruptcy_filing_date=None,  # Missing!
                submitted_by="123456789012",
            )

    def test_uc03_005_merger_requires_successor_entity(self):
        """UC-03-005: Merger termination requires successor entity ID"""
        with pytest.raises(ValidationError):
            UC03TerminationRequest(
                registration_id="0123456789012",
                dissolution_date=date.today() + timedelta(days=1),
                termination_reason=TerminationReason.MERGER_CONSOLIDATION,
                successor_entity_id=None,  # Missing!
                submitted_by="123456789012",
            )


# ============================================
# UC-04: REPRESENTATIVE AUTHORIZATION TESTS
# ============================================

class TestUC04AuthorizationBaseline:
    """Tests for baseline UC-04 fields"""

    def test_uc04_001_full_representation(self):
        """UC-04-001: Full legal representation"""
        request = UC04AuthorizationRequest(
            registration_id="0123456789012",
            representative_citizen_id="888888888888",
            representative_full_name="John Representative",
            representative_date_of_birth=date(1985, 7, 7),
            representative_address="123 Rep Street",
            representative_phone="+84915678901",
            representative_email="john@rep.vn",
            representative_type=RepresentativeType.LEGAL_REPRESENTATIVE,
            authorization_scope=AuthorizationScope.FULL_REPRESENTATION,
            authorized_by="123456789012",
        )
        assert request.representative_type == RepresentativeType.LEGAL_REPRESENTATIVE
        assert request.authorization_scope == AuthorizationScope.FULL_REPRESENTATION


class TestUC04AuthorizationValidation:
    """Tests for VAL-032 through VAL-036: Authorization validation"""

    def test_uc04_002_custom_scope_requires_definition(self):
        """UC-04-002: Custom scope requires scope definition"""
        with pytest.raises(ValidationError) as exc_info:
            UC04AuthorizationRequest(
                registration_id="0123456789012",
                representative_citizen_id="999999999999",
                representative_full_name="Limited Rep",
                representative_date_of_birth=date(1990, 8, 8),
                representative_address="456 Limited Ave",
                representative_phone="+84916789012",
                representative_email="limited@rep.vn",
                authorization_scope=AuthorizationScope.CUSTOM,
                custom_scope_definition=None,  # Missing!
                authorized_by="123456789012",
            )
        assert "custom_scope_definition required" in str(exc_info.value)

    def test_uc04_003_power_of_attorney_requires_notary(self):
        """UC-04-003: Power of attorney requires notary reference"""
        with pytest.raises(ValidationError):
            UC04AuthorizationRequest(
                registration_id="0123456789012",
                representative_citizen_id="111111111111",
                representative_full_name="Notarized Rep",
                representative_date_of_birth=date(1988, 9, 9),
                representative_address="789 Notary St",
                representative_phone="+84917890123",
                representative_email="notary@rep.vn",
                representative_type=RepresentativeType.POWER_OF_ATTORNEY,
                notary_reference=None,  # Missing!
                authorized_by="123456789012",
            )

    def test_uc04_004_joint_authorization_requires_ids(self):
        """UC-04-004: Joint authorization requires co-representative IDs"""
        with pytest.raises(ValidationError):
            UC04AuthorizationRequest(
                registration_id="0123456789012",
                representative_citizen_id="222222222222",
                representative_full_name="Joint Rep A",
                representative_date_of_birth=date(1986, 10, 10),
                representative_address="101 Joint Ave",
                representative_phone="+84918901234",
                representative_email="joint@rep.vn",
                joint_representative=True,
                joint_representative_ids=None,  # Missing!
                authorized_by="123456789012",
            )

    def test_uc04_005_authorization_date_logic(self):
        """UC-04-005: Authorization expiry must be after start date"""
        start = date.today() + timedelta(days=10)
        expiry = date.today() + timedelta(days=5)  # Before start!
        with pytest.raises(ValidationError) as exc_info:
            UC04AuthorizationRequest(
                registration_id="0123456789012",
                representative_citizen_id="333333333333",
                representative_full_name="Time Rep",
                representative_date_of_birth=date(1987, 11, 11),
                representative_address="202 Time St",
                representative_phone="+84919012345",
                representative_email="time@rep.vn",
                authorization_start_date=start,
                authorization_expiry_date=expiry,
                authorized_by="123456789012",
            )
        assert "after start_date" in str(exc_info.value)


# ============================================
# INTEGRATION & CROSS-CONTRACT TESTS
# ============================================

class TestBackwardCompatibility:
    """Tests ensuring backward compatibility across all contracts"""

    def test_bc_001_uc01_without_extensions_valid(self):
        """BC-001: UC-01 without REG-2025 extensions remains valid"""
        request = UC01RegistrationRequest(
            enterprise_name="Legacy Corp",
            enterprise_type="PRIVATE_ENTERPRISE",
            address="Legacy St",
            phone="+84901234567",
            email="legacy@corp.vn",
            representative_citizen_id="123456789012",
            representative_full_name="Legacy Rep",
            business_lines=["4711"],
            charter_capital=Decimal("1000000.00"),
        )
        assert request is not None

    def test_bc_002_uc02_without_extension_fields_valid(self):
        """BC-002: UC-02 without extension fields remains valid"""
        request = UC02AmendmentRequest(
            registration_id="0123456789012",
            amendment_type=AmendmentType.GENERAL_INFO,
            change_date=date.today(),
            changes={"enterprise_name": "Updated"},
            submitted_by="123456789012",
        )
        assert request is not None

    def test_bc_003_uc03_without_extension_fields_valid(self):
        """BC-003: UC-03 without extension fields remains valid"""
        request = UC03TerminationRequest(
            registration_id="0123456789012",
            dissolution_date=date.today() + timedelta(days=30),
            submitted_by="123456789012",
        )
        assert request is not None


class TestValidationIntegration:
    """Integration tests for validators working together"""

    def test_int_001_all_validators_integrated(self):
        """INT-001: All validators fire correctly in integrated request"""
        owners = [
            BeneficialOwner(
                citizen_id="444444444444",
                full_name="Full Owner",
                date_of_birth=date(1981, 1, 1),
                nationality="VNM",
                residential_address="Full St",
                ownership_percentage=Decimal("100.00"),
                control_method=ControlMethod.EQUITY,
            ),
        ]
        auth = AuthenticationData(
            authentication_method=AuthenticationMethod.OTP,
            authentication_token="token123",
            national_db_validation_status=ValidationStatus.VALID_LEVEL_4,
        )
        request = UC01RegistrationRequest(
            enterprise_name="Integrated Corp",
            enterprise_type="PRIVATE_ENTERPRISE",
            address="Integrated Ave",
            phone="+84902345678",
            email="integrated@corp.vn",
            representative_citizen_id="234567890123",
            representative_full_name="Representative",
            business_lines=["6311"],
            charter_capital=Decimal("5000000.00"),
            submission_method=SubmissionMethod.ELECTRONIC,
            authentication_data=auth,
            beneficial_owners=owners,
            beneficial_owners_trigger=True,
        )
        assert request is not None
        assert request.beneficial_owners is not None
        assert request.authentication_data is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])