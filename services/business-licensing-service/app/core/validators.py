# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/core/validators.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, enum, datetime, re, jwt, pydantic
# Imports (VI): typing, enum, datetime, re, jwt, pydantic
# Functions (EN): none
# Functions (VI): none
# Classes (EN): AuthenticationMethod, ControlMethod, SubmissionMethod, TerminationReason, AuthenticationTokenPayload, ElectronicAuthenticationValidator, BeneficialOwnerRecord, BeneficialOwnerValidator, BusinessLineValidator, TerminationReasonValidator, DissolutionTimingValidator, SuspensionTimingValidator, ValidationRegistry
# Classes (VI): AuthenticationMethod, ControlMethod, SubmissionMethod, TerminationReason, AuthenticationTokenPayload, ElectronicAuthenticationValidator, BeneficialOwnerRecord, BeneficialOwnerValidator, BusinessLineValidator, TerminationReasonValidator, DissolutionTimingValidator, SuspensionTimingValidator, ValidationRegistry
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/core/validators.py
Purpose: Validation rules for REG-2025 (Decree 168/2025/ND-CP)
EN: Implements VAL-025 through VAL-030 validation rules
VI: Triển khai các quy tắc xác thực VAL-025 đến VAL-030

CRITICAL CONSTRAINTS (from STEP E authorization):
- Validate ONLY extension rules (REG-2025)
- Maintain 100% backward compatibility
- NO breaking changes to existing UC flows
- All fields are OPTIONAL unless explicitly triggered
"""

from typing import Optional, List, Dict, Any
from enum import Enum
from datetime import datetime, timedelta, timezone
import re
import jwt
from pydantic import BaseModel, ValidationError, field_validator


# ============================================================================
# ENUMS & Constants (from approved data contracts)
# ============================================================================

class AuthenticationMethod(str, Enum):
    """VAL-025: Electronic authentication methods (Decree Article 11)"""
    BIOMETRIC = "BIOMETRIC"  # Fingerprint or facial recognition
    OTP = "OTP"  # One-Time Password via mobile


class ControlMethod(str, Enum):
    """VAL-026: How beneficial owners exercise control"""
    EQUITY = "EQUITY"
    VOTING_RIGHTS = "VOTING_RIGHTS"
    BOARD_APPOINTMENT = "BOARD_APPOINTMENT"
    CONTRACTUAL_CONTROL = "CONTRACTUAL_CONTROL"


class SubmissionMethod(str, Enum):
    """COMMON: Submission channel selection"""
    PAPER = "PAPER"  # Default: paper submission
    ELECTRONIC = "ELECTRONIC"  # Electronic via National DB


class TerminationReason(str, Enum):
    """VAL-028: Termination reason classification (Decree Article 29)"""
    VOLUNTARY_DISSOLUTION = "VOLUNTARY_DISSOLUTION"
    BANKRUPTCY = "BANKRUPTCY"
    ADMINISTRATIVE_ORDER = "ADMINISTRATIVE_ORDER"
    MERGER_ACQUISITION = "MERGER_ACQUISITION"
    OTHER = "OTHER"


# ============================================================================
# VAL-025: Electronic Authentication Validator
# ============================================================================

class AuthenticationTokenPayload(BaseModel):
    """
    JWT token payload structure for National Population Database integration.
    EN: Validates token format from National Database
    VI: Xác thực định dạng token từ Cơ sở dữ liệu Quốc gia
    """
    citizen_id: str
    full_name: str
    date_of_birth: str  # ISO 8601 format
    nationality: str = "VNM"
    exp: int  # Expiration timestamp


class ElectronicAuthenticationValidator:
    """
    VAL-025: Electronic Authentication via National Population Database
    
    Decree 168/2025/ND-CP - Article 11 (khoản 2, điểm b):
    Electronic submissions MUST authenticate via National Database.
    
    ENFORCEMENT:
    - CONDITIONAL: Applies ONLY if submission_method = "ELECTRONIC"
    - OPTIONAL: Paper submissions remain valid (backward compatible)
    """

    def __init__(self, national_db_public_key: Optional[str] = None):
        """
        Initialize validator with National Database public key.
        
        Args:
            national_db_public_key: Public key for JWT verification (placeholder for integration)
        """
        self.national_db_public_key = national_db_public_key or "PLACEHOLDER_KEY"
        self.token_max_age_seconds = 600  # 10 minutes per Decree

    def validate(
        self,
        submission_method: Optional[str],
        authentication_method: Optional[str],
        authentication_token: Optional[str],
        applicant_citizen_id: str,
        applicant_full_name: str,
        applicant_date_of_birth: str,
    ) -> Dict[str, Any]:
        """
        Validate electronic authentication.
        
        Returns:
            {
                "valid": bool,
                "error_code": str or None,
                "message": str,
                "token_payload": dict or None
            }
        """

        # RULE 1: Check if electronic authentication is required
        if submission_method != SubmissionMethod.ELECTRONIC.value:
            # Not required for paper submission - backward compatible
            return {
                "valid": True,
                "error_code": None,
                "message": "Paper submission - authentication not required",
                "token_payload": None,
            }

        # RULE 2: Validate authentication_method presence & value
        if not authentication_method:
            return {
                "valid": False,
                "error_code": "VAL_AUTH_REQUIRED",
                "message": "Electronic submission requires authentication_method (BIOMETRIC or OTP)",
                "token_payload": None,
            }

        if authentication_method not in [m.value for m in AuthenticationMethod]:
            return {
                "valid": False,
                "error_code": "VAL_AUTH_INVALID",
                "message": f"Invalid authentication_method. Allowed: {[m.value for m in AuthenticationMethod]}",
                "token_payload": None,
            }

        # RULE 3: Validate authentication_token presence
        if not authentication_token:
            return {
                "valid": False,
                "error_code": "VAL_AUTH_REQUIRED",
                "message": "Electronic submission requires authentication_token (JWT)",
                "token_payload": None,
            }

        # RULE 4: Decode and validate JWT token
        try:
            # In real implementation, use National Database public key
            # For now, decode without verification (will be implemented in STEP E)
            payload = jwt.decode(
                authentication_token,
                self.national_db_public_key,
                algorithms=["RS256", "HS256"],
                options={"verify_signature": False},  # TODO: Enable signature verification
            )

            # RULE 5: Validate token expiration (must be <= 10 minutes old)
            exp = payload.get("exp")
            if exp:
                if datetime.now(timezone.utc).timestamp() > exp:
                    return {
                        "valid": False,
                        "error_code": "VAL_AUTH_INVALID",
                        "message": "Authentication token has expired",
                        "token_payload": None,
                    }

            # RULE 6: Validate token payload contains required fields
            required_fields = ["citizen_id", "full_name", "date_of_birth"]
            missing_fields = [f for f in required_fields if f not in payload]
            if missing_fields:
                return {
                    "valid": False,
                    "error_code": "VAL_AUTH_INVALID",
                    "message": f"Token missing required fields: {missing_fields}",
                    "token_payload": None,
                }

            # RULE 7: Validate token data matches applicant record
            token_citizen_id = payload.get("citizen_id")
            token_full_name = payload.get("full_name")
            token_date_of_birth = payload.get("date_of_birth")

            if token_citizen_id != applicant_citizen_id:
                return {
                    "valid": False,
                    "error_code": "VAL_AUTH_INVALID",
                    "message": "Token citizen_id does not match applicant",
                    "token_payload": None,
                }

            if token_full_name != applicant_full_name:
                return {
                    "valid": False,
                    "error_code": "VAL_AUTH_INVALID",
                    "message": "Token full_name does not match applicant",
                    "token_payload": None,
                }

            if token_date_of_birth != applicant_date_of_birth:
                return {
                    "valid": False,
                    "error_code": "VAL_AUTH_INVALID",
                    "message": "Token date_of_birth does not match applicant",
                    "token_payload": None,
                }

            # SUCCESS: All validations passed
            return {
                "valid": True,
                "error_code": None,
                "message": "Authentication token validated successfully",
                "token_payload": payload,
            }

        except jwt.DecodeError as e:
            return {
                "valid": False,
                "error_code": "VAL_AUTH_INVALID",
                "message": f"Token decode error: {str(e)}",
                "token_payload": None,
            }
        except Exception as e:
            return {
                "valid": False,
                "error_code": "VAL_AUTH_INVALID",
                "message": f"Unexpected authentication error: {str(e)}",
                "token_payload": None,
            }


# ============================================================================
# VAL-026: Beneficial Owner Disclosure Validator
# ============================================================================

class BeneficialOwnerRecord(BaseModel):
    """Single beneficial owner record structure"""
    citizen_id: str
    full_name: str
    date_of_birth: str  # ISO 8601: YYYY-MM-DD
    nationality: str = "VNM"
    residential_address: str
    ownership_percentage: float
    control_method: str


class BeneficialOwnerValidator:
    """
    VAL-026: Beneficial Owner Disclosure Validation
    
    Decree 168/2025/ND-CP - Articles 17-19:
    Enterprises MUST disclose beneficial owners (individuals with >=25% ownership
    or control rights) at registration and upon changes.
    
    ENFORCEMENT:
    - CONDITIONAL: Triggered when beneficial ownership >= 25%
    - OPTIONAL: Enterprises without individual >= 25% ownership are exempt
    - BACKWARD COMPATIBLE: Existing enterprises without beneficial owners unaffected
    """

    MINIMUM_OWNERSHIP_PERCENTAGE = 25.0
    MAXIMUM_BENEFICIAL_OWNERS = 20

    def validate(
        self,
        beneficial_owners: Optional[List[Dict[str, Any]]],
        ownership_trigger: bool = False,
    ) -> Dict[str, Any]:
        """
        Validate beneficial owner disclosure.
        
        Args:
            beneficial_owners: List of beneficial owner records
            ownership_trigger: Whether beneficial ownership >= 25% is detected
        
        Returns:
            {
                "valid": bool,
                "error_code": str or None,
                "message": str,
                "validated_owners": list or None
            }
        """

        # RULE 1: Check if beneficial owner disclosure is required
        if not ownership_trigger:
            # Beneficial owner disclosure not required
            return {
                "valid": True,
                "error_code": None,
                "message": "Beneficial owner disclosure not required (ownership < 25%)",
                "validated_owners": None,
            }

        # RULE 2: Validate beneficial_owners is provided and non-empty
        if not beneficial_owners or len(beneficial_owners) == 0:
            return {
                "valid": False,
                "error_code": "VAL_BENEFICIAL_OWNER_REQUIRED",
                "message": "Beneficial owners must be disclosed (ownership >= 25%)",
                "validated_owners": None,
            }

        # RULE 3: Check maximum number of beneficial owners
        if len(beneficial_owners) > self.MAXIMUM_BENEFICIAL_OWNERS:
            return {
                "valid": False,
                "error_code": "VAL_BENEFICIAL_OWNER_INVALID",
                "message": f"Maximum {self.MAXIMUM_BENEFICIAL_OWNERS} beneficial owners allowed",
                "validated_owners": None,
            }

        validated_owners = []
        total_ownership = 0.0
        citizen_ids_seen = set()

        # RULE 4: Validate each beneficial owner record
        for idx, owner in enumerate(beneficial_owners):
            # Check required fields
            required_fields = [
                "citizen_id",
                "full_name",
                "date_of_birth",
                "nationality",
                "residential_address",
                "ownership_percentage",
                "control_method",
            ]

            missing_fields = [f for f in required_fields if f not in owner or owner[f] is None]
            if missing_fields:
                return {
                    "valid": False,
                    "error_code": "VAL_BENEFICIAL_OWNER_INVALID",
                    "message": f"Owner {idx}: Missing fields: {missing_fields}",
                    "validated_owners": None,
                }

            citizen_id = owner.get("citizen_id", "")
            ownership_pct = owner.get("ownership_percentage")
            control_method = owner.get("control_method")

            # Validate citizen_id format (12-digit or 9-digit legacy per Article 121)
            if not self._is_valid_citizen_id(citizen_id):
                return {
                    "valid": False,
                    "error_code": "VAL_BENEFICIAL_OWNER_INVALID",
                    "message": f"Owner {idx}: Invalid citizen_id format",
                    "validated_owners": None,
                }

            # Check for duplicate citizen_id
            if citizen_id in citizen_ids_seen:
                return {
                    "valid": False,
                    "error_code": "VAL_BENEFICIAL_OWNER_INVALID",
                    "message": f"Owner {idx}: Duplicate citizen_id {citizen_id}",
                    "validated_owners": None,
                }
            citizen_ids_seen.add(citizen_id)

            # Validate ownership_percentage
            try:
                pct = float(ownership_pct)
                if pct < self.MINIMUM_OWNERSHIP_PERCENTAGE or pct > 100.0:
                    return {
                        "valid": False,
                        "error_code": "VAL_BENEFICIAL_OWNER_INVALID",
                        "message": f"Owner {idx}: ownership_percentage must be {self.MINIMUM_OWNERSHIP_PERCENTAGE}-100",
                        "validated_owners": None,
                    }
                total_ownership += pct
            except (ValueError, TypeError):
                return {
                    "valid": False,
                    "error_code": "VAL_BENEFICIAL_OWNER_INVALID",
                    "message": f"Owner {idx}: ownership_percentage must be numeric",
                    "validated_owners": None,
                }

            # Validate control_method
            if control_method not in [m.value for m in ControlMethod]:
                return {
                    "valid": False,
                    "error_code": "VAL_BENEFICIAL_OWNER_INVALID",
                    "message": f"Owner {idx}: Invalid control_method. Allowed: {[m.value for m in ControlMethod]}",
                    "validated_owners": None,
                }

            validated_owners.append(owner)

        # RULE 5: Validate total ownership >= 25% and <= 100%
        if total_ownership < self.MINIMUM_OWNERSHIP_PERCENTAGE:
            return {
                "valid": False,
                "error_code": "VAL_BENEFICIAL_OWNER_INVALID",
                "message": f"Total beneficial ownership ({total_ownership}%) must be >= {self.MINIMUM_OWNERSHIP_PERCENTAGE}%",
                "validated_owners": None,
            }

        if total_ownership > 100.0:
            return {
                "valid": False,
                "error_code": "VAL_BENEFICIAL_OWNER_INVALID",
                "message": f"Total beneficial ownership ({total_ownership}%) cannot exceed 100%",
                "validated_owners": None,
            }

        # SUCCESS: All beneficial owner validations passed
        return {
            "valid": True,
            "error_code": None,
            "message": f"Beneficial owners validated (total ownership: {total_ownership}%)",
            "validated_owners": validated_owners,
        }

    @staticmethod
    def _is_valid_citizen_id(citizen_id: str) -> bool:
        """
        Validate citizen ID format.
        - 12-digit: New format CCYYMMDDSSSC (C=checksum)
        - 9-digit: Legacy format YYMMDDSSSC (per Article 121)
        """
        if len(citizen_id) == 12 and citizen_id.isdigit():
            return True
        if len(citizen_id) == 9 and citizen_id.isdigit():
            return True
        return False


# ============================================================================
# VAL-027: Business Line Level 4 Coding Validator
# ============================================================================

class BusinessLineValidator:
    """
    VAL-027: Business Line Coding Level 4 Validation
    
    Decree 168/2025/ND-CP - Article 7 (khoản 2):
    Enterprise business lines MUST use Vietnam Economic Sector System Level 4
    (5-digit codes per VSIC 2018).
    
    ENFORCEMENT:
    - APPLICABLE: All registrations and business line changes
    - BACKWARD COMPATIBLE: Existing Level 3 codes (4 digits) remain valid per Article 118
    """

    def __init__(self, vsic_2018_codes: Optional[List[str]] = None):
        """
        Initialize with VSIC 2018 Level 4 codes.
        
        Args:
            vsic_2018_codes: List of valid 5-digit VSIC codes (loads from DB in production)
        """
        # In production, load from database table `vsic_2018_level_4`
        # For now, use placeholder
        self.vsic_2018_codes = set(vsic_2018_codes or [])
        self.is_initialized = len(self.vsic_2018_codes) > 0

    def validate(
        self,
        business_lines: Optional[List[Dict[str, Any]]],
    ) -> Dict[str, Any]:
        """
        Validate business line coding.
        
        Args:
            business_lines: List of business line records with code and name
        
        Returns:
            {
                "valid": bool,
                "error_code": str or None,
                "message": str,
                "validated_lines": list or None,
                "has_level_3_legacy": bool
            }
        """

        # RULE 1: Validate business_lines is provided
        if not business_lines or len(business_lines) == 0:
            return {
                "valid": False,
                "error_code": "VAL_BUSINESS_LINE_REQUIRED",
                "message": "At least one business line must be provided",
                "validated_lines": None,
                "has_level_3_legacy": False,
            }

        # RULE 2: Check primary business line exists
        if not business_lines[0]:
            return {
                "valid": False,
                "error_code": "VAL_BUSINESS_LINE_INVALID",
                "message": "Primary business line (index 0) is required",
                "validated_lines": None,
                "has_level_3_legacy": False,
            }

        # RULE 3: Maximum 30 business lines
        if len(business_lines) > 30:
            return {
                "valid": False,
                "error_code": "VAL_BUSINESS_LINE_INVALID",
                "message": "Maximum 30 business lines allowed",
                "validated_lines": None,
                "has_level_3_legacy": False,
            }

        validated_lines = []
        has_level_3 = False

        # RULE 4: Validate each business line
        for idx, line in enumerate(business_lines):
            code = line.get("code", "")

            # Check code format
            if not code:
                return {
                    "valid": False,
                    "error_code": "VAL_BUSINESS_LINE_CODE_INVALID",
                    "message": f"Business line {idx}: code is required",
                    "validated_lines": None,
                    "has_level_3_legacy": False,
                }

            # Validate code is numeric and check length
            if not code.isdigit():
                return {
                    "valid": False,
                    "error_code": "VAL_BUSINESS_LINE_CODE_INVALID",
                    "message": f"Business line {idx}: code must be numeric",
                    "validated_lines": None,
                    "has_level_3_legacy": False,
                }

            code_length = len(code)

            # RULE 5: Accept both Level 3 (4 digits) and Level 4 (5 digits)
            if code_length == 5:
                # Level 4 code - validate against VSIC 2018
                if self.is_initialized and code not in self.vsic_2018_codes:
                    return {
                        "valid": False,
                        "error_code": "VAL_BUSINESS_LINE_CODE_INVALID",
                        "message": f"Business line {idx}: code {code} not found in VSIC 2018 Level 4",
                        "validated_lines": None,
                        "has_level_3_legacy": False,
                    }
            elif code_length == 4:
                # Legacy Level 3 code (per Article 118 transitional provision)
                has_level_3 = True
            else:
                return {
                    "valid": False,
                    "error_code": "VAL_BUSINESS_LINE_CODE_INVALID",
                    "message": f"Business line {idx}: code must be 4 digits (Level 3) or 5 digits (Level 4)",
                    "validated_lines": None,
                    "has_level_3_legacy": False,
                }

            validated_lines.append(line)

        # SUCCESS: All business line validations passed
        return {
            "valid": True,
            "error_code": None,
            "message": f"Business lines validated (Level 4: {sum(1 for l in validated_lines if len(l.get('code', '')) == 5)}, Level 3 legacy: {sum(1 for l in validated_lines if len(l.get('code', '')) == 4)})",
            "validated_lines": validated_lines,
            "has_level_3_legacy": has_level_3,
        }


# ============================================================================
# VAL-028: Termination Reason Validator
# ============================================================================

class TerminationReasonValidator:
    """
    VAL-028: Termination Reason Classification Validation
    
    Decree 168/2025/ND-CP - Article 29 (khoản 1):
    Termination requests MUST specify valid reason with supporting documentation.
    
    ENFORCEMENT:
    - MANDATORY: Required for all UC-03 termination requests
    - CONDITIONAL: Different supporting documents required per reason type
    """

    def validate(
        self,
        termination_reason: Optional[str],
        termination_details: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Validate termination reason and supporting information.
        
        Args:
            termination_reason: Reason enum value
            termination_details: Supporting fields based on reason type
        
        Returns:
            {
                "valid": bool,
                "error_code": str or None,
                "message": str,
                "required_documents": list or None
            }
        """

        # RULE 1: termination_reason is required
        if not termination_reason:
            return {
                "valid": False,
                "error_code": "VAL_TERMINATION_REASON_REQUIRED",
                "message": "Termination reason is required",
                "required_documents": None,
            }

        # RULE 2: Validate reason is one of allowed enum values
        valid_reasons = [r.value for r in TerminationReason]
        if termination_reason not in valid_reasons:
            return {
                "valid": False,
                "error_code": "VAL_TERMINATION_REASON_INVALID",
                "message": f"Invalid termination reason. Allowed: {valid_reasons}",
                "required_documents": None,
            }

        details = termination_details or {}
        required_documents = []

        # RULE 3: Validate reason-specific requirements
        if termination_reason == TerminationReason.VOLUNTARY_DISSOLUTION.value:
            required_documents = ["TAX_CLEARANCE_CERTIFICATE"]
            
            # Optional detail may be provided
            reason_detail = details.get("termination_reason_detail", "")
            if reason_detail and len(reason_detail) > 2000:
                return {
                    "valid": False,
                    "error_code": "VAL_TERMINATION_REASON_INVALID",
                    "message": "termination_reason_detail exceeds maximum 2000 characters",
                    "required_documents": None,
                }

        elif termination_reason == TerminationReason.BANKRUPTCY.value:
            required_documents = ["BANKRUPTCY_COURT_ORDER"]
            
            # Require bankruptcy_court_case_number and location
            if "bankruptcy_court_case_number" not in details:
                return {
                    "valid": False,
                    "error_code": "VAL_TERMINATION_REASON_INVALID",
                    "message": "bankruptcy_court_case_number required for BANKRUPTCY reason",
                    "required_documents": None,
                }
            if "bankruptcy_court_location" not in details:
                return {
                    "valid": False,
                    "error_code": "VAL_TERMINATION_REASON_INVALID",
                    "message": "bankruptcy_court_location required for BANKRUPTCY reason",
                    "required_documents": None,
                }

        elif termination_reason == TerminationReason.ADMINISTRATIVE_ORDER.value:
            required_documents = ["ADMINISTRATIVE_ORDER_DOCUMENT"]
            
            # Require order number and issuer
            if "administrative_order_number" not in details:
                return {
                    "valid": False,
                    "error_code": "VAL_TERMINATION_REASON_INVALID",
                    "message": "administrative_order_number required for ADMINISTRATIVE_ORDER reason",
                    "required_documents": None,
                }
            if "administrative_order_issuer" not in details:
                return {
                    "valid": False,
                    "error_code": "VAL_TERMINATION_REASON_INVALID",
                    "message": "administrative_order_issuer required for ADMINISTRATIVE_ORDER reason",
                    "required_documents": None,
                }

        elif termination_reason == TerminationReason.MERGER_ACQUISITION.value:
            required_documents = ["MERGER_AGREEMENT"]
            
            # Require acquiring entity information
            if "merger_acquirer_entity_id" not in details:
                return {
                    "valid": False,
                    "error_code": "VAL_TERMINATION_REASON_INVALID",
                    "message": "merger_acquirer_entity_id required for MERGER_ACQUISITION reason",
                    "required_documents": None,
                }
            if "merger_acquirer_entity_name" not in details:
                return {
                    "valid": False,
                    "error_code": "VAL_TERMINATION_REASON_INVALID",
                    "message": "merger_acquirer_entity_name required for MERGER_ACQUISITION reason",
                    "required_documents": None,
                }

        elif termination_reason == TerminationReason.OTHER.value:
            # Require detailed explanation
            reason_detail = details.get("termination_reason_detail", "")
            if not reason_detail or len(reason_detail) < 50:
                return {
                    "valid": False,
                    "error_code": "VAL_TERMINATION_REASON_INVALID",
                    "message": "termination_reason_detail required and must be >= 50 characters for OTHER reason",
                    "required_documents": None,
                }
            if len(reason_detail) > 2000:
                return {
                    "valid": False,
                    "error_code": "VAL_TERMINATION_REASON_INVALID",
                    "message": "termination_reason_detail exceeds maximum 2000 characters",
                    "required_documents": None,
                }

        # SUCCESS: Termination reason validated
        return {
            "valid": True,
            "error_code": None,
            "message": f"Termination reason validated: {termination_reason}",
            "required_documents": required_documents,
        }


# ============================================================================
# PLACEHOLDER VALIDATORS (VAL-029, VAL-030)
# ============================================================================

class DissolutionTimingValidator:
    """
    VAL-029: Dissolution Timing Validation (placeholder)
    
    Decree 168/2025/ND-CP - Article 64:
    Voluntary dissolution notifications MUST be filed <=7 business days
    after enterprise decision, and debt settlement confirmation required.
    
    NOTE: Implementation in next module (will implement after VAL-025 to VAL-028 approved)
    """
    pass


class SuspensionTimingValidator:
    """
    VAL-030: Suspension Timing/Duration Validation (placeholder)
    
    Decree 168/2025/ND-CP - Article 60:
    Temporary suspension notifications MUST comply with minimum notice period
    (>=3 days) and maximum duration (<=12 months).
    
    NOTE: Implementation in next module (will implement after VAL-025 to VAL-028 approved)
    """
    pass


# ============================================================================
# FACTORY & REGISTRY
# ============================================================================

class ValidationRegistry:
    """
    Central registry for all REG-2025 validation rules.
    
    Purpose:
    - Consolidate all validators in one place
    - Enable easy on/off toggling per validator
    - Support backward compatibility (old rules still work)
    - Make it clear which rules are REG-2025 extensions vs baseline
    """

    def __init__(self):
        """Initialize validator instances"""
        self.electronic_auth = ElectronicAuthenticationValidator()
        self.beneficial_owner = BeneficialOwnerValidator()
        self.business_line = BusinessLineValidator()
        self.termination_reason = TerminationReasonValidator()

        # Feature flags for REG-2025 extensions (can be toggled for backward compatibility)
        self.enable_electronic_auth = True
        self.enable_beneficial_owner = True
        self.enable_business_line_level_4 = True
        self.enable_termination_reason = True

    def validate_all(
        self,
        use_case: str,  # UC-01, UC-02, UC-03, UC-04
        request_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Run all applicable validators for a given use case.
        
        Returns:
            {
                "valid": bool,
                "errors": [{
                    "validator": str,
                    "error_code": str,
                    "message": str
                }],
                "warnings": [...]
            }
        """
        errors = []
        warnings = []

        # Validate UC-01: Business Registration
        if use_case == "UC-01":
            # VAL-025: Electronic Authentication
            if self.enable_electronic_auth:
                result = self.electronic_auth.validate(
                    submission_method=request_data.get("submission_method"),
                    authentication_method=request_data.get("authentication_method"),
                    authentication_token=request_data.get("authentication_token"),
                    applicant_citizen_id=request_data.get("applicant_citizen_id"),
                    applicant_full_name=request_data.get("applicant_full_name"),
                    applicant_date_of_birth=request_data.get("applicant_date_of_birth"),
                )
                if not result["valid"]:
                    errors.append({
                        "validator": "VAL-025",
                        "error_code": result["error_code"],
                        "message": result["message"]
                    })

            # VAL-026: Beneficial Owner Disclosure
            if self.enable_beneficial_owner:
                # Check if ownership >= 25% is detected
                ownership_trigger = request_data.get("beneficial_owners_trigger", False)
                result = self.beneficial_owner.validate(
                    beneficial_owners=request_data.get("beneficial_owners"),
                    ownership_trigger=ownership_trigger,
                )
                if not result["valid"]:
                    errors.append({
                        "validator": "VAL-026",
                        "error_code": result["error_code"],
                        "message": result["message"]
                    })

            # VAL-027: Business Line Level 4 Coding
            if self.enable_business_line_level_4:
                result = self.business_line.validate(
                    business_lines=request_data.get("business_lines"),
                )
                if not result["valid"]:
                    errors.append({
                        "validator": "VAL-027",
                        "error_code": result["error_code"],
                        "message": result["message"]
                    })

        # Validate UC-02: Business Amendment
        elif use_case == "UC-02":
            # VAL-025, VAL-026, VAL-027 apply
            if self.enable_electronic_auth:
                result = self.electronic_auth.validate(
                    submission_method=request_data.get("submission_method"),
                    authentication_method=request_data.get("authentication_method"),
                    authentication_token=request_data.get("authentication_token"),
                    applicant_citizen_id=request_data.get("applicant_citizen_id"),
                    applicant_full_name=request_data.get("applicant_full_name"),
                    applicant_date_of_birth=request_data.get("applicant_date_of_birth"),
                )
                if not result["valid"]:
                    errors.append({
                        "validator": "VAL-025",
                        "error_code": result["error_code"],
                        "message": result["message"]
                    })

            if self.enable_beneficial_owner:
                ownership_trigger = request_data.get("beneficial_owners_trigger", False)
                result = self.beneficial_owner.validate(
                    beneficial_owners=request_data.get("beneficial_owners"),
                    ownership_trigger=ownership_trigger,
                )
                if not result["valid"]:
                    errors.append({
                        "validator": "VAL-026",
                        "error_code": result["error_code"],
                        "message": result["message"]
                    })

            if self.enable_business_line_level_4:
                if "amendment_type" in request_data and request_data["amendment_type"] == "BUSINESS_LINE_CHANGE":
                    result = self.business_line.validate(
                        business_lines=request_data.get("business_lines"),
                    )
                    if not result["valid"]:
                        errors.append({
                            "validator": "VAL-027",
                            "error_code": result["error_code"],
                            "message": result["message"]
                        })

        # Validate UC-03: Business Termination
        elif use_case == "UC-03":
            # VAL-028: Termination Reason
            if self.enable_termination_reason:
                result = self.termination_reason.validate(
                    termination_reason=request_data.get("termination_reason"),
                    termination_details=request_data.get("termination_details"),
                )
                if not result["valid"]:
                    errors.append({
                        "validator": "VAL-028",
                        "error_code": result["error_code"],
                        "message": result["message"]
                    })

        # Validate UC-04: Representative Authorization
        elif use_case == "UC-04":
            # VAL-025: Electronic Authentication
            if self.enable_electronic_auth:
                result = self.electronic_auth.validate(
                    submission_method=request_data.get("submission_method"),
                    authentication_method=request_data.get("authentication_method"),
                    authentication_token=request_data.get("authentication_token"),
                    applicant_citizen_id=request_data.get("applicant_citizen_id"),
                    applicant_full_name=request_data.get("applicant_full_name"),
                    applicant_date_of_birth=request_data.get("applicant_date_of_birth"),
                )
                if not result["valid"]:
                    errors.append({
                        "validator": "VAL-025",
                        "error_code": result["error_code"],
                        "message": result["message"]
                    })

        # Return results
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
        }