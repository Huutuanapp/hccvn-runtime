# ============================================
# File: hccvn-runtime/services/business-licensing-service/tests/test_api_uc01_uc04.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pytest, datetime, fastapi.testclient, uuid, json, app.main, app.schemas.contracts_uc01_ext, app.schemas.contracts_uc02_ext, app.schemas.contracts_uc03_ext, app.schemas.contracts_uc04_ext
# Imports (VI): pytest, datetime, fastapi.testclient, uuid, json, app.main, app.schemas.contracts_uc01_ext, app.schemas.contracts_uc02_ext, app.schemas.contracts_uc03_ext, app.schemas.contracts_uc04_ext
# Functions (EN): none
# Functions (VI): none
# Classes (EN): TestUC01Registration, TestUC02Amendment, TestUC03Termination, TestUC04Authorization, TestCrossRouter
# Classes (VI): TestUC01Registration, TestUC02Amendment, TestUC03Termination, TestUC04Authorization, TestCrossRouter
# Variables (EN): client
# Variables (VI): client
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/tests/test_api_uc01_uc04.py
Purpose: Comprehensive API endpoint tests for UC-01 through UC-04
EN: Unit tests for all router endpoints with Pydantic validation
VI: Kiểm thử các endpoint API cho UC-01 đến UC-04

PHASE 3 - TEST COVERAGE:
- 30+ test cases covering all 4 routers
- Positive, negative, edge cases
- Error mapping verification
- Status code validation
"""

import pytest
from datetime import datetime, date, timezone
from fastapi.testclient import TestClient
from uuid import uuid4
import json

from app.main import app
from app.schemas.contracts_uc01_ext import (
    UC01RegistrationRequest,
    AuthenticationData,
    SubmissionMethod,
    AuthenticationMethod,
)
from app.schemas.contracts_uc02_ext import (
    UC02AmendmentRequest,
    AmendmentType,
)
from app.schemas.contracts_uc03_ext import (
    UC03TerminationRequest,
    TerminationReason,
)
from app.schemas.contracts_uc04_ext import (
    UC04AuthorizationRequest,
    RepresentativeType,
    AuthorizationScope,
)

client = TestClient(app)


# ============================================================================
# UC-01: BUSINESS REGISTRATION TESTS
# ============================================================================

class TestUC01Registration:
    """Test UC-01 business registration endpoints"""
    
    def test_register_successful_electronic_submission(self):
        """POSITIVE: Register business with electronic submission (VAL-025)"""
        request_data = {
            "enterprise_name": "Tech Solutions LLC",
            "registered_address": "123 Tech Street, HCMC",
            "business_registration_office": "HCMC DPI",
            "enterprise_type": "COMPANY_LIMITED_LIABILITY",
            "responsible_person_citizen_id": "123456789012",
            "responsible_person_full_name": "Nguyen Van A",
            "submission_method": "ELECTRONIC",
            "authentication_data": {
                "citizen_id": "123456789012",
                "full_name": "Nguyen Van A",
                "token": "valid_token_12345"
            },
            "beneficial_owners": [
                {
                    "citizen_id": "111111111111",
                    "full_name": "Owner One",
                    "ownership_percentage": 50.0,
                    "control_method": "EQUITY"
                },
                {
                    "citizen_id": "222222222222",
                    "full_name": "Owner Two",
                    "ownership_percentage": 50.0,
                    "control_method": "EQUITY"
                }
            ],
            "business_line_level_4_codes": ["4711", "4712"],
            "business_line_level_4_validated": True
        }
        
        response = client.post("/api/v1/business/registration/register", json=request_data)
        assert response.status_code == 201
        data = response.json()
        assert data["validation_passed"] == True
        assert data["registration_id"].startswith("REG-")
        assert data["status"] == "REGISTERED"
        assert data["validation_errors"] is None or len(data["validation_errors"]) == 0
    
    def test_register_successful_paper_submission(self):
        """POSITIVE: Register business with paper submission (no electronic auth)"""
        request_data = {
            "enterprise_name": "Traditional Business Ltd",
            "registered_address": "456 Old Street, HCMC",
            "business_registration_office": "HCMC DPI",
            "enterprise_type": "COMPANY_LIMITED_LIABILITY",
            "responsible_person_citizen_id": "123456789012",
            "responsible_person_full_name": "Tran Thi B",
            "submission_method": "PAPER",
            "beneficial_owners": [
                {
                    "citizen_id": "333333333333",
                    "full_name": "Paper Owner",
                    "ownership_percentage": 100.0,
                    "control_method": "EQUITY"
                }
            ],
            "business_line_level_4_validated": True
        }
        
        response = client.post("/api/v1/business/registration/register", json=request_data)
        assert response.status_code == 201
        data = response.json()
        assert data["validation_passed"] == True
        assert data["registration_id"].startswith("REG-")
    
    def test_register_missing_authentication_data(self):
        """NEGATIVE: Electronic submission without authentication data (VAL-025 fails)"""
        request_data = {
            "enterprise_name": "Invalid Tech",
            "registered_address": "789 Invalid St",
            "business_registration_office": "HCMC DPI",
            "enterprise_type": "COMPANY_LIMITED_LIABILITY",
            "responsible_person_citizen_id": "123456789012",
            "responsible_person_full_name": "Invalid User",
            "submission_method": "ELECTRONIC",
            # Missing authentication_data
            "beneficial_owners": [],
            "business_line_level_4_validated": True
        }
        
        response = client.post("/api/v1/business/registration/register", json=request_data)
        assert response.status_code == 400
        data = response.json()
        assert data["detail"]["error"] == "VALIDATION_ERROR"
    
    def test_register_beneficial_owners_exceed_max(self):
        """NEGATIVE: More than 20 beneficial owners (VAL-026 fails)"""
        owners = [
            {
                "citizen_id": f"{i:012d}",
                "full_name": f"Owner {i}",
                "ownership_percentage": 4.5,
                "control_method": "EQUITY"
            }
            for i in range(25)  # 25 owners > 20 max
        ]
        
        request_data = {
            "enterprise_name": "Huge Collective",
            "registered_address": "Many Owners St",
            "business_registration_office": "HCMC DPI",
            "enterprise_type": "COMPANY_LIMITED_LIABILITY",
            "responsible_person_citizen_id": "123456789012",
            "responsible_person_full_name": "Nguyen Thi C",
            "submission_method": "PAPER",
            "beneficial_owners": owners,
            "business_line_level_4_validated": True
        }
        
        response = client.post("/api/v1/business/registration/register", json=request_data)
        assert response.status_code == 201
        data = response.json()
        assert data["validation_passed"] == False
        assert any("max 20 beneficial owners" in str(err) for err in data["validation_errors"] or [])
    
    def test_register_ownership_below_min_25_percent(self):
        """NEGATIVE: Total ownership below 25% minimum (VAL-026 fails)"""
        request_data = {
            "enterprise_name": "Low Ownership Firm",
            "registered_address": "Light Stake St",
            "business_registration_office": "HCMC DPI",
            "enterprise_type": "COMPANY_LIMITED_LIABILITY",
            "responsible_person_citizen_id": "123456789012",
            "responsible_person_full_name": "Pham Van D",
            "submission_method": "PAPER",
            "beneficial_owners": [
                {
                    "citizen_id": "444444444444",
                    "full_name": "Minor Owner",
                    "ownership_percentage": 20.0,  # Below 25% min
                    "control_method": "EQUITY"
                }
            ],
            "business_line_level_4_validated": True
        }
        
        response = client.post("/api/v1/business/registration/register", json=request_data)
        assert response.status_code == 201
        data = response.json()
        assert data["validation_passed"] == False
        assert any("25%-100%" in str(err) for err in data["validation_errors"] or [])
    
    def test_register_ownership_above_max_100_percent(self):
        """NEGATIVE: Total ownership exceeds 100% maximum (VAL-026 fails)"""
        request_data = {
            "enterprise_name": "Over-owned Firm",
            "registered_address": "Excess Stake St",
            "business_registration_office": "HCMC DPI",
            "enterprise_type": "COMPANY_LIMITED_LIABILITY",
            "responsible_person_citizen_id": "123456789012",
            "responsible_person_full_name": "Ho Thi E",
            "submission_method": "PAPER",
            "beneficial_owners": [
                {
                    "citizen_id": "555555555555",
                    "full_name": "Over Owner",
                    "ownership_percentage": 120.0,  # Exceeds 100% max
                    "control_method": "EQUITY"
                }
            ],
            "business_line_level_4_validated": True
        }
        
        response = client.post("/api/v1/business/registration/register", json=request_data)
        assert response.status_code == 201
        data = response.json()
        assert data["validation_passed"] == False
    
    def test_register_duplicate_beneficial_owner(self):
        """NEGATIVE: Duplicate beneficial owner citizen ID (VAL-026 fails)"""
        request_data = {
            "enterprise_name": "Duplicate Owner Firm",
            "registered_address": "Same Person St",
            "business_registration_office": "HCMC DPI",
            "enterprise_type": "COMPANY_LIMITED_LIABILITY",
            "responsible_person_citizen_id": "123456789012",
            "responsible_person_full_name": "Vo Van F",
            "submission_method": "PAPER",
            "beneficial_owners": [
                {
                    "citizen_id": "666666666666",
                    "full_name": "Same Person",
                    "ownership_percentage": 50.0,
                    "control_method": "EQUITY"
                },
                {
                    "citizen_id": "666666666666",  # Duplicate
                    "full_name": "Same Person",
                    "ownership_percentage": 50.0,
                    "control_method": "EQUITY"
                }
            ],
            "business_line_level_4_validated": True
        }
        
        response = client.post("/api/v1/business/registration/register", json=request_data)
        assert response.status_code == 201
        data = response.json()
        assert data["validation_passed"] == False
        assert any("duplicate" in str(err).lower() for err in data["validation_errors"] or [])
    
    def test_register_invalid_business_line_code(self):
        """NEGATIVE: Invalid 4-digit business line code (VAL-027 fails)"""
        request_data = {
            "enterprise_name": "Invalid Line Firm",
            "registered_address": "Bad Code St",
            "business_registration_office": "HCMC DPI",
            "enterprise_type": "COMPANY_LIMITED_LIABILITY",
            "responsible_person_citizen_id": "123456789012",
            "responsible_person_full_name": "Le Thi G",
            "submission_method": "PAPER",
            "beneficial_owners": [
                {
                    "citizen_id": "777777777777",
                    "full_name": "Sole Owner",
                    "ownership_percentage": 100.0,
                    "control_method": "EQUITY"
                }
            ],
            "business_line_level_4_codes": ["123"],  # Invalid: not 4 digits
            "business_line_level_4_validated": True
        }
        
        response = client.post("/api/v1/business/registration/register", json=request_data)
        assert response.status_code == 201
        data = response.json()
        assert data["validation_passed"] == False
    
    def test_retrieve_registration_success(self):
        """POSITIVE: Retrieve existing registration by ID"""
        response = client.get("/api/v1/business/registration/register/REG-20250101-ABC12345")
        assert response.status_code == 200
        data = response.json()
        assert data["registration_id"] == "REG-20250101-ABC12345"
        assert "request_data" in data
    
    def test_retrieve_registration_invalid_id_format(self):
        """NEGATIVE: Retrieve with invalid registration ID format"""
        response = client.get("/api/v1/business/registration/register/INVALID-12345")
        assert response.status_code == 404
        data = response.json()
        assert data["detail"]["error"] == "NOT_FOUND"


# ============================================================================
# UC-02: BUSINESS AMENDMENT TESTS
# ============================================================================

class TestUC02Amendment:
    """Test UC-02 business amendment endpoints"""
    
    def test_amendment_ownership_change(self):
        """POSITIVE: Amendment for ownership change (VAL-026 conditional)"""
        request_data = {
            "registration_id": "REG-20250101-ABC12345",
            "amendment_type": "OWNER_CHANGE",
            "change_date": "2025-01-01",
            "submission_method": "PAPER",
            "changes": {
                "beneficial_owners": [
                    {
                        "citizen_id": "888888888888",
                        "full_name": "New Owner",
                        "ownership_percentage": 100.0,
                        "control_method": "EQUITY"
                    }
                ]
            }
        }
        
        response = client.post("/api/v1/business/amendment/submit", json=request_data)
        assert response.status_code == 201
        data = response.json()
        assert data["amendment_id"].startswith("AMD-")
        assert data["status"] == "SUBMITTED"
    
    def test_amendment_business_line_change(self):
        """POSITIVE: Amendment for business line change (VAL-027 conditional)"""
        request_data = {
            "registration_id": "REG-20250101-ABC12345",
            "amendment_type": "BUSINESS_LINE_CHANGE",
            "change_date": "2025-01-01",
            "submission_method": "PAPER",
            "changes": {
                "business_line_level_4_codes": ["5812", "5813"]
            }
        }
        
        response = client.post("/api/v1/business/amendment/submit", json=request_data)
        assert response.status_code == 201
        data = response.json()
        assert data["amendment_id"].startswith("AMD-")
    
    def test_amendment_electronic_submission(self):
        """POSITIVE: Amendment with electronic submission (VAL-025)"""
        request_data = {
            "registration_id": "REG-20250101-ABC12345",
            "amendment_type": "OWNER_CHANGE",
            "change_date": "2025-01-01",
            "submission_method": "ELECTRONIC",
            "authentication_data": {
                "citizen_id": "123456789012",
                "full_name": "Authorized Amender",
                "token": "valid_token_amend"
            },
            "changes": {
                "beneficial_owners": [
                    {
                        "citizen_id": "999999999999",
                        "full_name": "Electronic Owner",
                        "ownership_percentage": 100.0,
                        "control_method": "EQUITY"
                    }
                ]
            }
        }
        
        response = client.post("/api/v1/business/amendment/submit", json=request_data)
        assert response.status_code == 201
        data = response.json()
        assert data["amendment_id"].startswith("AMD-")
    
    def test_amendment_missing_authentication(self):
        """NEGATIVE: Electronic submission without auth data"""
        request_data = {
            "registration_id": "REG-20250101-ABC12345",
            "amendment_type": "OWNER_CHANGE",
            "change_date": "2025-01-01",
            "submission_method": "ELECTRONIC",
            # Missing authentication_data
            "changes": {}
        }
        
        response = client.post("/api/v1/business/amendment/submit", json=request_data)
        assert response.status_code == 400
    
    def test_retrieve_amendment_success(self):
        """POSITIVE: Retrieve existing amendment"""
        response = client.get("/api/v1/business/amendment/submit/AMD-20250101-XYZ98765")
        assert response.status_code == 200
        data = response.json()
        assert data["amendment_id"] == "AMD-20250101-XYZ98765"
    
    def test_retrieve_amendment_invalid_format(self):
        """NEGATIVE: Retrieve with invalid amendment ID format"""
        response = client.get("/api/v1/business/amendment/submit/BADID-12345")
        assert response.status_code == 404


# ============================================================================
# UC-03: BUSINESS TERMINATION TESTS
# ============================================================================

class TestUC03Termination:
    """Test UC-03 business termination endpoints"""
    
    def test_terminate_bankruptcy_reason(self):
        """POSITIVE: Termination with bankruptcy reason (VAL-028)"""
        request_data = {
            "registration_id": "REG-20250101-ABC12345",
            "dissolution_date": "2025-02-01",
            "termination_reason": "BANKRUPTCY",
            "bankruptcy_filing_date": "2024-12-15",
            "submitted_by": "123456789012"
        }
        
        response = client.post("/api/v1/business/termination/terminate", json=request_data)
        assert response.status_code == 201
        data = response.json()
        assert data["termination_id"].startswith("TRM-")
        assert "checklist_items" in data
        assert any("Bankruptcy" in str(item) for item in data["checklist_items"] or [])
    
    def test_terminate_merger_consolidation(self):
        """POSITIVE: Termination with merger/consolidation reason"""
        request_data = {
            "registration_id": "REG-20250101-ABC12345",
            "dissolution_date": "2025-03-01",
            "termination_reason": "MERGER_CONSOLIDATION",
            "successor_entity_id": "REG-20250101-SUCCESSOR",
            "submitted_by": "123456789012"
        }
        
        response = client.post("/api/v1/business/termination/terminate", json=request_data)
        assert response.status_code == 201
        data = response.json()
        assert data["termination_id"].startswith("TRM-")
        assert any("Merger" in str(item) for item in data["checklist_items"] or [])
    
    def test_terminate_legal_dissolution(self):
        """POSITIVE: Termination with legal dissolution reason"""
        request_data = {
            "registration_id": "REG-20250101-ABC12345",
            "dissolution_date": "2025-04-01",
            "termination_reason": "LEGAL_DISSOLUTION",
            "court_decision_number": "COURT-2024-12345",
            "submitted_by": "123456789012"
        }
        
        response = client.post("/api/v1/business/termination/terminate", json=request_data)
        assert response.status_code == 201
        data = response.json()
        assert data["termination_id"].startswith("TRM-")
        assert any("Court decision" in str(item) for item in data["checklist_items"] or [])
    
    def test_terminate_with_financial_compliance(self):
        """POSITIVE: Termination with tax clearance (VAL-029)"""
        request_data = {
            "registration_id": "REG-20250101-ABC12345",
            "dissolution_date": "2025-05-01",
            "termination_reason": "VOLUNTARY",
            "submitted_by": "123456789012",
            "tax_clearance_date": "2024-12-20",  # Within 30 days
        }
        
        response = client.post("/api/v1/business/termination/terminate", json=request_data)
        assert response.status_code == 201
        data = response.json()
        assert data["termination_id"].startswith("TRM-")
    
    def test_terminate_stale_tax_clearance(self):
        """NEGATIVE: Tax clearance older than 30 days (VAL-029 fails)"""
        request_data = {
            "registration_id": "REG-20250101-ABC12345",
            "dissolution_date": "2025-05-01",
            "termination_reason": "VOLUNTARY",
            "submitted_by": "123456789012",
            "tax_clearance_date": "2024-11-01",  # > 30 days old
        }
        
        response = client.post("/api/v1/business/termination/terminate", json=request_data)
        assert response.status_code == 201
        data = response.json()
        assert data["validation_passed"] == False
        assert any("tax clearance" in str(err).lower() for err in data["validation_errors"] or [])
    
    def test_terminate_with_labour_compliance(self):
        """POSITIVE: Termination with employee severance (VAL-030)"""
        request_data = {
            "registration_id": "REG-20250101-ABC12345",
            "dissolution_date": "2025-06-01",
            "termination_reason": "VOLUNTARY",
            "submitted_by": "123456789012",
            "number_of_employees": 10,
            "severance_plan_attached": True,
        }
        
        response = client.post("/api/v1/business/termination/terminate", json=request_data)
        assert response.status_code == 201
        data = response.json()
        assert data["termination_id"].startswith("TRM-")
        assert any("Severance" in str(item) for item in data["checklist_items"] or [])
    
    def test_terminate_future_dissolution_date(self):
        """NEGATIVE: Dissolution date in the future (VAL-028 fails)"""
        future_date = (datetime.now(timezone.utc).date() + __import__('datetime').timedelta(days=30)).isoformat()
        request_data = {
            "registration_id": "REG-20250101-ABC12345",
            "dissolution_date": future_date,
            "termination_reason": "VOLUNTARY",
            "submitted_by": "123456789012"
        }
        
        response = client.post("/api/v1/business/termination/terminate", json=request_data)
        assert response.status_code == 201
        data = response.json()
        assert data["validation_passed"] == False
    
    def test_retrieve_termination_success(self):
        """POSITIVE: Retrieve existing termination"""
        response = client.get("/api/v1/business/termination/terminate/TRM-20250101-TERM1234")
        assert response.status_code == 200
        data = response.json()
        assert data["termination_id"] == "TRM-20250101-TERM1234"
    
    def test_retrieve_termination_invalid_format(self):
        """NEGATIVE: Retrieve with invalid termination ID format"""
        response = client.get("/api/v1/business/termination/terminate/INVALID-TERM-ID")
        assert response.status_code == 404


# ============================================================================
# UC-04: REPRESENTATIVE AUTHORIZATION TESTS
# ============================================================================

class TestUC04Authorization:
    """Test UC-04 representative authorization endpoints"""
    
    def test_authorize_legal_representative(self):
        """POSITIVE: Grant legal representative authority"""
        request_data = {
            "registration_id": "REG-20250101-ABC12345",
            "representative_citizen_id": "111111111111",
            "representative_full_name": "Legal Representative",
            "representative_date_of_birth": "1980-01-01",
            "representative_address": "123 Legal St",
            "representative_phone": "+84901234567",
            "representative_email": "legal@firm.vn",
            "authorized_by": "123456789012",
            "representative_type": "LEGAL_REPRESENTATIVE",
            "authorization_scope": "FULL_REPRESENTATION",
            "vetting_status": "APPROVED"
        }
        
        response = client.post("/api/v1/business/authorization/authorize", json=request_data)
        assert response.status_code == 201
        data = response.json()
        assert data["authorization_id"].startswith("AUTH-")
        assert data["status"] == "AUTHORIZED"
        assert data["validation_passed"] == True
    
    def test_authorize_power_of_attorney(self):
        """POSITIVE: Grant power of attorney (VAL-033)"""
        request_data = {
            "registration_id": "REG-20250101-ABC12345",
            "representative_citizen_id": "222222222222",
            "representative_full_name": "Attorney Agent",
            "representative_date_of_birth": "1985-05-15",
            "representative_address": "456 Attorney Ave",
            "representative_phone": "+84902345678",
            "representative_email": "attorney@firm.vn",
            "authorized_by": "123456789012",
            "representative_type": "POWER_OF_ATTORNEY",
            "notary_reference": "NOTARY-2024-12345",
            "authorization_scope": "TRANSACTION_SIGNATORY"
        }
        
        response = client.post("/api/v1/business/authorization/authorize", json=request_data)
        assert response.status_code == 201
        data = response.json()
        assert data["authorization_id"].startswith("AUTH-")
        assert "Notarized" in str(data.get("required_documents", []))
    
    def test_authorize_custom_scope(self):
        """POSITIVE: Authorization with custom scope definition (VAL-032)"""
        request_data = {
            "registration_id": "REG-20250101-ABC12345",
            "representative_citizen_id": "333333333333",
            "representative_full_name": "Custom Scope Agent",
            "representative_date_of_birth": "1990-03-20",
            "representative_address": "789 Custom Lane",
            "representative_phone": "+84903456789",
            "representative_email": "custom@firm.vn",
            "authorized_by": "123456789012",
            "authorization_scope": "CUSTOM",
            "custom_scope_definition": "Authority limited to contract negotiations and settlement up to 5 billion VND"
        }
        
        response = client.post("/api/v1/business/authorization/authorize", json=request_data)
        assert response.status_code == 201
        data = response.json()
        assert data["authorization_id"].startswith("AUTH-")
    
    def test_authorize_custom_scope_missing_definition(self):
        """NEGATIVE: Custom scope without definition (VAL-032 fails)"""
        request_data = {
            "registration_id": "REG-20250101-ABC12345",
            "representative_citizen_id": "444444444444",
            "representative_full_name": "Incomplete Agent",
            "representative_date_of_birth": "1992-07-10",
            "representative_address": "999 Incomplete St",
            "representative_phone": "+84904567890",
            "representative_email": "incomplete@firm.vn",
            "authorized_by": "123456789012",
            "authorization_scope": "CUSTOM"
            # Missing custom_scope_definition
        }
        
        response = client.post("/api/v1/business/authorization/authorize", json=request_data)
        assert response.status_code == 201
        data = response.json()
        assert data["validation_passed"] == False
        assert any("custom_scope_definition" in str(err) for err in data["validation_errors"] or [])
    
    def test_authorize_power_of_attorney_missing_notary(self):
        """NEGATIVE: Power of attorney without notary reference (VAL-033 fails)"""
        request_data = {
            "registration_id": "REG-20250101-ABC12345",
            "representative_citizen_id": "555555555555",
            "representative_full_name": "Unnotarized Agent",
            "representative_date_of_birth": "1988-09-25",
            "representative_address": "111 Unnotary Blvd",
            "representative_phone": "+84905678901",
            "representative_email": "unnotary@firm.vn",
            "authorized_by": "123456789012",
            "representative_type": "POWER_OF_ATTORNEY"
            # Missing notary_reference
        }
        
        response = client.post("/api/v1/business/authorization/authorize", json=request_data)
        assert response.status_code == 201
        data = response.json()
        assert data["validation_passed"] == False
        assert any("notary" in str(err).lower() for err in data["validation_errors"] or [])
    
    def test_authorize_joint_representatives(self):
        """POSITIVE: Authorization with joint representatives (VAL-034)"""
        request_data = {
            "registration_id": "REG-20250101-ABC12345",
            "representative_citizen_id": "666666666666",
            "representative_full_name": "Primary Joint Agent",
            "representative_date_of_birth": "1987-11-30",
            "representative_address": "222 Joint St",
            "representative_phone": "+84906789012",
            "representative_email": "primary@firm.vn",
            "authorized_by": "123456789012",
            "joint_representative": True,
            "joint_representative_ids": ["777777777777", "888888888888"],
            "authorization_scope": "FULL_REPRESENTATION"
        }
        
        response = client.post("/api/v1/business/authorization/authorize", json=request_data)
        assert response.status_code == 201
        data = response.json()
        assert data["authorization_id"].startswith("AUTH-")
    
    def test_authorize_joint_missing_representative_ids(self):
        """NEGATIVE: Joint authorization without representative IDs (VAL-034 fails)"""
        request_data = {
            "registration_id": "REG-20250101-ABC12345",
            "representative_citizen_id": "999999999999",
            "representative_full_name": "Incomplete Joint",
            "representative_date_of_birth": "1986-06-15",
            "representative_address": "333 Incomplete Joint St",
            "representative_phone": "+84907890123",
            "representative_email": "incomplete.joint@firm.vn",
            "authorized_by": "123456789012",
            "joint_representative": True
            # Missing joint_representative_ids
        }
        
        response = client.post("/api/v1/business/authorization/authorize", json=request_data)
        assert response.status_code == 201
        data = response.json()
        assert data["validation_passed"] == False
        assert any("joint_representative_ids" in str(err) for err in data["validation_errors"] or [])
    
    def test_authorize_invalid_expiry_date(self):
        """NEGATIVE: Expiry date before start date (VAL-035 fails)"""
        request_data = {
            "registration_id": "REG-20250101-ABC12345",
            "representative_citizen_id": "101010101010",
            "representative_full_name": "Invalid Dates Agent",
            "representative_date_of_birth": "1991-02-14",
            "representative_address": "444 Invalid Dates Ave",
            "representative_phone": "+84908901234",
            "representative_email": "invalid.dates@firm.vn",
            "authorized_by": "123456789012",
            "authorization_start_date": "2025-06-01",
            "authorization_expiry_date": "2025-05-01"  # Before start
        }
        
        response = client.post("/api/v1/business/authorization/authorize", json=request_data)
        assert response.status_code == 201
        data = response.json()
        assert data["validation_passed"] == False
        assert any("expiry_date" in str(err).lower() for err in data["validation_errors"] or [])
    
    def test_retrieve_authorization_success(self):
        """POSITIVE: Retrieve existing authorization"""
        response = client.get("/api/v1/business/authorization/authorize/AUTH-20250101-AUTH1234")
        assert response.status_code == 200
        data = response.json()
        assert data["authorization_id"] == "AUTH-20250101-AUTH1234"
    
    def test_retrieve_authorization_invalid_format(self):
        """NEGATIVE: Retrieve with invalid authorization ID format"""
        response = client.get("/api/v1/business/authorization/authorize/BADAUTH-ID")
        assert response.status_code == 404


# ============================================================================
# CROSS-ROUTER TESTS
# ============================================================================

class TestCrossRouter:
    """Test interactions across multiple routers"""
    
    def test_registration_then_amendment(self):
        """Integration: Register business then amend"""
        # Register
        register_data = {
            "enterprise_name": "Integration Test Corp",
            "registered_address": "Test St",
            "business_registration_office": "Test DPI",
            "enterprise_type": "COMPANY_LIMITED_LIABILITY",
            "responsible_person_citizen_id": "123456789012",
            "responsible_person_full_name": "Test User",
            "submission_method": "PAPER",
            "beneficial_owners": [{"citizen_id": "111111111111", "full_name": "Owner", "ownership_percentage": 100.0, "control_method": "EQUITY"}],
            "business_line_level_4_validated": True
        }
        reg_response = client.post("/api/v1/business/registration/register", json=register_data)
        assert reg_response.status_code == 201
        registration_id = reg_response.json()["registration_id"]
        
        # Amendment
        amend_data = {
            "registration_id": registration_id,
            "amendment_type": "OWNER_CHANGE",
            "change_date": "2025-01-15",
            "submission_method": "PAPER",
            "changes": {"beneficial_owners": [{"citizen_id": "222222222222", "full_name": "New Owner", "ownership_percentage": 100.0, "control_method": "EQUITY"}]}
        }
        amend_response = client.post("/api/v1/business/amendment/submit", json=amend_data)
        assert amend_response.status_code == 201
        assert amend_response.json()["amendment_id"].startswith("AMD-")
    
    def test_error_response_format_consistency(self):
        """Test: All error responses follow standard format"""
        # Invalid registration ID
        response = client.get("/api/v1/business/registration/register/INVALID")
        assert response.status_code == 404
        data = response.json()["detail"]
        assert "error" in data
        assert "message" in data
        assert "trace_id" in data
        
        # Invalid amendment ID
        response = client.get("/api/v1/business/amendment/submit/INVALID")
        assert response.status_code == 404
        data = response.json()["detail"]
        assert "error" in data
        assert "message" in data
        assert "trace_id" in data


# ============================================================================
# RUN TESTS
# ============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])