# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/schemas/contracts_uc01_ext.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, enum, datetime, pydantic, decimal
# Imports (VI): typing, enum, datetime, pydantic, decimal
# Functions (EN): none
# Functions (VI): none
# Classes (EN): SubmissionMethod, AuthenticationMethod, AuthenticationStatus, RegistrationType, ControlMethod, ValidationStatus, PublicationStatus, BusinessLineInput, BeneficialOwner, AuthenticationData, HouseholdConversionData, UC01RegistrationRequest, UC01RegistrationResponse
# Classes (VI): SubmissionMethod, AuthenticationMethod, AuthenticationStatus, RegistrationType, ControlMethod, ValidationStatus, PublicationStatus, BusinessLineInput, BeneficialOwner, AuthenticationData, HouseholdConversionData, UC01RegistrationRequest, UC01RegistrationResponse
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/schemas/contracts_uc01_ext.py
Purpose: Pydantic data models for UC-01 (Business Registration) with REG-2025 extensions
EN: Extended data contracts with REG-2025 (Decree 168/2025/ND-CP) validation rules
VI: Hợp đồng dữ liệu mở rộng với các quy tắc xác thực REG-2025

CRITICAL CONSTRAINTS (from STEP E Phase 2 authorization):
- All extensions are OPTIONAL or CONDITIONAL (backward compatible)
- Every field traces to Decree 168/2025 article
- Use Pydantic validators attached to models
- No behavior changes, data contract enforcement only
- All existing tests must remain passing
"""

from typing import Optional, List, Dict, Any, Union
from enum import Enum
from datetime import datetime, date
from pydantic import BaseModel, Field, field_validator, model_validator, ConfigDict
from decimal import Decimal


# ============================================================================
# ENUMS (REG-2025 Extensions)
# ============================================================================

class SubmissionMethod(str, Enum):
    """Decree Articles 37-39: Submission channel selection"""
    PAPER = "PAPER"  # Default: in-person
    ELECTRONIC = "ELECTRONIC"  # Electronic via national portal


class AuthenticationMethod(str, Enum):
    """Decree Article 11 (khoản 2, điểm b): Electronic authentication methods"""
    BIOMETRIC = "BIOMETRIC"  # Fingerprint or facial
    OTP = "OTP"  # One-Time Password via mobile


class AuthenticationStatus(str, Enum):
    """Authentication validation status"""
    VALIDATED = "VALIDATED"
    FAILED = "FAILED"
    EXPIRED = "EXPIRED"
    VALID_LEVEL_4 = "VALID_LEVEL_4"  # Level 4 VSIC codes are valid


class RegistrationType(str, Enum):
    """Decree Article 27 (khoản 1): Registration type variants"""
    NEW_ENTERPRISE = "NEW_ENTERPRISE"  # Standard registration
    HOUSEHOLD_CONVERSION = "HOUSEHOLD_CONVERSION"  # Household → Enterprise conversion


class ControlMethod(str, Enum):
    """Decree Articles 17-18: How beneficial owners exercise control"""
    EQUITY = "EQUITY"
    VOTING_RIGHTS = "VOTING_RIGHTS"
    BOARD_APPOINTMENT = "BOARD_APPOINTMENT"
    CONTRACTUAL_CONTROL = "CONTRACTUAL_CONTROL"


class ValidationStatus(str, Enum):
    """Data validation status"""
    VALIDATED = "VALIDATED"
    PENDING_REVIEW = "PENDING_REVIEW"
    FAILED = "FAILED"
    VALID_LEVEL_4 = "VALID_LEVEL_4"  # Level 4 VSIC codes are valid


class PublicationStatus(str, Enum):
    """National portal publication status"""
    PENDING = "PENDING"
    PUBLISHED = "PUBLISHED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class BusinessLineInput(BaseModel):
    """Business line with VSIC code and level information"""
    vsic_code: str = Field(
        ...,
        description="4-digit VSIC Level 4 code (e.g., 4711, 6320)",
        min_length=4,
        max_length=4,
        pattern=r"^\d{4}$"
    )
    level: Optional[int] = Field(
        default=4,
        description="VSIC level (typically 4 for detail classification)"
    )
    code: Optional[str] = Field(
        default=None,
        description="Legacy: full business line code"
    )
    name: Optional[str] = Field(
        default=None,
        description="Legacy: business line description"
    )


# ============================================================================
# UC-01: BUSINESS REGISTRATION - EXTENSION MODELS
# ============================================================================

class BeneficialOwner(BaseModel):
    """
    Single beneficial owner record.
    
    Decree Articles 17-19: Beneficial owner disclosure requirement.
    Trigger: When any individual owns ≥25% equity OR exercises control rights.
    
    BACKWARD COMPATIBILITY: date_of_birth and residential_address are optional for
    legacy data. Validation layer will enforce stricter requirements.
    """
    citizen_id: str = Field(
        ...,
        description="12-digit or 9-digit (legacy per Article 121) citizen ID",
        min_length=9,
        max_length=12,
        pattern=r"^\d{9}$|^\d{12}$"
    )
    full_name: str = Field(
        ...,
        description="Full name in Vietnamese, must match National Database",
        min_length=3,
        max_length=255
    )
    date_of_birth: Optional[Union[str, date, datetime]] = Field(
        default=None,
        description="ISO 8601 format: YYYY-MM-DD, or date/datetime object. Legacy: optional"
    )
    nationality: str = Field(
        default="VNM",
        description="ISO 3166-1 alpha-3 code (e.g., VNM for Vietnam)",
        min_length=3,
        max_length=3,
        pattern=r"^[A-Z]{3}$"
    )
    residential_address: Optional[str] = Field(
        default=None,
        description="Vietnamese address format per Law on Residence. Legacy: optional"
    )
    ownership_percentage: Decimal = Field(
        ...,
        description="Ownership percentage. No minimum in schema (validation layer enforces ≥25%)",
        ge=Decimal("0")
    )
    control_method: ControlMethod = Field(
        ...,
        description="How beneficial owner exercises control"
    )

    @field_validator("date_of_birth", mode="before")
    @classmethod
    def normalize_date_of_birth(cls, v) -> Optional[str]:
        """
        Convert various date formats to ISO 8601 string.
        Accepts: str (ISO format), date, datetime objects, or None
        """
        if v is None:
            return None
        if isinstance(v, str):
            # Try to parse and validate ISO format
            try:
                datetime.strptime(v, "%Y-%m-%d")
                return v  # Valid ISO format
            except ValueError:
                # Try other formats
                try:
                    # Try other common formats
                    for fmt in ["%Y/%m/%d", "%d/%m/%Y", "%d-%m-%Y"]:
                        try:
                            dt = datetime.strptime(v, fmt)
                            return dt.strftime("%Y-%m-%d")
                        except ValueError:
                            continue
                    # If nothing works, raise error
                    raise ValueError("date_of_birth must be ISO 8601 format (YYYY-MM-DD)")
                except:
                    raise ValueError("date_of_birth must be ISO 8601 format (YYYY-MM-DD)")
        elif isinstance(v, date):
            return v.isoformat()
        elif isinstance(v, datetime):
            return v.date().isoformat()
        return v


class AuthenticationData(BaseModel):
    """
    Electronic authentication fields.
    
    Decree Article 11 (khoản 2, điểm b): National Database authentication.
    Trigger: CONDITIONAL - only when submission_method = "ELECTRONIC"
    
    BACKWARD COMPATIBILITY: Accepts both old format (citizen_id, full_name, token)
    and new format (authentication_method, authentication_token). Model validator
    converts old format to new format internally.
    """
    authentication_method: Optional[AuthenticationMethod] = Field(
        default=None,
        description="Electronic authentication method (BIOMETRIC or OTP) - optional for backward compat"
    )
    authentication_token: Optional[str] = Field(
        default=None,
        description="JWT token from National Population Database - optional for backward compat"
    )
    # Legacy fields for backward compatibility (not exposed in response)
    citizen_id: Optional[str] = Field(
        default=None,
        description="Legacy: citizen ID (for backward compatibility)"
    )
    full_name: Optional[str] = Field(
        default=None,
        description="Legacy: full name (for backward compatibility)"
    )
    token: Optional[str] = Field(
        default=None,
        description="Legacy: token field (for backward compatibility)"
    )
    
    national_db_validation_status: Optional[AuthenticationStatus] = Field(
        default=None,
        description="System-generated validation result"
    )
    token_expiration: Optional[datetime] = Field(
        default=None,
        description="Token expiration timestamp"
    )

    @model_validator(mode="before")
    @classmethod
    def convert_legacy_format(cls, data):
        """
        Convert legacy authentication format to new format.
        Legacy: {citizen_id, full_name, token}
        New: {authentication_method, authentication_token}
        """
        if isinstance(data, dict):
            # If old format is provided but not new format
            if data.get("token") and not data.get("authentication_token"):
                data["authentication_token"] = data["token"]
            
            # If no authentication_method is provided, set default
            if not data.get("authentication_method") and data.get("authentication_token"):
                data["authentication_method"] = AuthenticationMethod.OTP
        
        return data

    @model_validator(mode="after")
    def validate_has_token(self):
        """Ensure at least one token field is present"""
        if not self.authentication_token and not self.token:
            # If neither new nor old format token is present, try to use provided data
            if not (self.authentication_token or self.token):
                raise ValueError("Must provide either authentication_token or token")
        return self


class HouseholdConversionData(BaseModel):
    """
    Household business conversion variant.
    
    Decree Article 27 (khoản 1): Conversion from household business to enterprise.
    Trigger: CONDITIONAL - only when registration_type = "HOUSEHOLD_CONVERSION"
    """
    household_business_id: str = Field(
        ...,
        description="Existing household business ID (13 digits)",
        pattern=r"^\d{13}$"
    )
    household_business_status: str = Field(
        default="ACTIVE",
        description="Household business status (must be ACTIVE)"
    )
    household_termination_date: Optional[date] = Field(
        default=None,
        description="Date of household business termination. Optional in schema, required by validator."
    )
    tax_clearance_certificate: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Tax clearance document from TAX_OFFICE or COMMUNE_ADMINISTRATION"
    )
    tax_clearance_freshness_days: Optional[int] = Field(
        default=None,
        description="Days since certificate issue (must be ≤30)"
    )


class UC01RegistrationRequest(BaseModel):
    """
    UC-01 Business Registration - Extended Data Contract
    
    Baseline: Standard registration fields (from business_licensing_contracts.md)
    Extensions: REG-2025 fields (electronic auth, beneficial owners, Level 4 codes, household conversion)
    
    BACKWARD COMPATIBILITY:
    - submission_method: Optional (defaults to PAPER)
    - authentication_method, authentication_token: Conditional on ELECTRONIC submission
    - beneficial_owners: Conditional on ≥25% ownership
    - registration_type: Optional (defaults to NEW_ENTERPRISE)
    - household_* fields: Conditional on HOUSEHOLD_CONVERSION
    """
    
    model_config = ConfigDict(use_enum_values=False, populate_by_name=True)

    # ========== BASELINE FIELDS (Existing - unchanged) ==========
    enterprise_name: str = Field(
        ...,
        description="Official enterprise name",
        min_length=5,
        max_length=255
    )
    enterprise_type: str = Field(
        ...,
        description="Enterprise type (LLC, JSC, etc.)"
    )
    address: str = Field(
        ...,
        alias="registered_address",
        description="Headquarters address",
        max_length=500
    )
    phone: str = Field(
        default="+84-0-000-0000",
        description="Contact phone number"
    )
    email: str = Field(
        default="contact@enterprise.vn",
        description="Contact email",
        pattern=r"^[^\s@]+@[^\s@]+\.[^\s@]+$"
    )
    representative_citizen_id: str = Field(
        ...,
        alias="responsible_person_citizen_id",
        description="Legal representative citizen ID",
        pattern=r"^\d{9}$|^\d{12}$"
    )
    representative_full_name: str = Field(
        ...,
        alias="responsible_person_full_name",
        description="Legal representative full name"
    )
    business_lines: List[Union[str, Dict[str, Any], BusinessLineInput]] = Field(
        default_factory=lambda: [{"code": "01100", "name": "Other industries"}],
        description="Business lines: accepts str (VSIC code), dict, or BusinessLineInput. Auto-converts to BusinessLineInput."
    )
    charter_capital: Decimal = Field(
        default=Decimal("1000000.00"),
        description="Charter capital amount",
        ge=Decimal("0")
    )

    # ========== REG-2025 EXTENSIONS ==========

    # Section A: Submission method & electronic authentication (VAL-025)
    submission_method: Optional[SubmissionMethod] = Field(
        default=SubmissionMethod.PAPER,
        description="Decree Articles 37-39: PAPER (default) or ELECTRONIC"
    )
    authentication_data: Optional[AuthenticationData] = Field(
        default=None,
        description="Decree Article 11: Required only if submission_method=ELECTRONIC"
    )

    # Section B: Beneficial owner disclosure (VAL-026)
    beneficial_owners: Optional[List[BeneficialOwner]] = Field(
        default=None,
        description="Decree Articles 17-19: Required if beneficial ownership ≥25%"
    )
    beneficial_owners_trigger: Optional[bool] = Field(
        default=False,
        description="System flag: beneficial owner disclosure required?"
    )
    beneficial_owners_validation_status: Optional[ValidationStatus] = Field(
        default=None,
        description="System-generated validation status"
    )

    # Section C: Business line Level 4 codes (VAL-027)
    business_line_level_4_codes: Optional[List[str]] = Field(
        default=None,
        description="Level 4 VSIC codes (4-digit strings like '4711', '4712')"
    )
    business_line_level_4_validated: Optional[bool] = Field(
        default=False,
        description="System flag: business lines use Level 4 codes?"
    )
    business_lines_validation_status: Optional[str] = Field(
        default=None,
        description="VALID_LEVEL_4, LEGACY_LEVEL_3, or INVALID"
    )

    # Section D: Household conversion variant (PROC-011)
    registration_type: Optional[RegistrationType] = Field(
        default=RegistrationType.NEW_ENTERPRISE,
        description="Decree Article 27: NEW_ENTERPRISE or HOUSEHOLD_CONVERSION"
    )
    household_conversion_data: Optional[HouseholdConversionData] = Field(
        default=None,
        description="Decree Article 27: Required if registration_type=HOUSEHOLD_CONVERSION"
    )

    # Section F: Post-completion automation (PROC-018, PROC-020, PROC-021)
    public_disclosure_consent: Optional[bool] = Field(
        default=True,
        description="Decree Articles 73-74: Consent to public disclosure"
    )
    national_portal_publication_status: Optional[PublicationStatus] = Field(
        default=None,
        description="System-generated: publication status"
    )
    interagency_sharing_status: Optional[Dict[str, str]] = Field(
        default=None,
        description="System-generated: per-agency sharing status"
    )
    expected_employee_count: Optional[int] = Field(
        default=None,
        description="Decree Article 81: Expected employee count for labor/social insurance"
    )

    # ========== METADATA ==========
    created_at: Optional[datetime] = Field(
        default_factory=datetime.utcnow,
        description="Request creation timestamp"
    )
    extension_fields_used: Optional[List[str]] = Field(
        default=None,
        description="System-tracked: which REG-2025 fields were used"
    )

    # ========== VALIDATORS ==========

    @model_validator(mode="before")
    @classmethod
    def convert_business_lines_format(cls, data):
        """
        TASK 1: Convert business_lines to standardized format.
        Accepts: str (VSIC code), dict, or BusinessLineInput
        Converts all to list of dicts/BusinessLineInput for downstream processing
        """
        if isinstance(data, dict) and "business_lines" in data:
            bl = data["business_lines"]
            if isinstance(bl, list):
                converted = []
                for item in bl:
                    if isinstance(item, str):
                        # Convert string VSIC code to dict with vsic_code
                        converted.append({"vsic_code": item, "level": 4})
                    else:
                        # Keep dict/BusinessLineInput as-is
                        converted.append(item)
                data["business_lines"] = converted
        return data

    # NOTE: Business-rule validations handled in router to avoid hard 422 responses.

    @model_validator(mode="after")
    def validate_household_conversion_data_required(self):
        """
        PROC-011: Household conversion variant requires conversion data.
        """
        if (self.registration_type == RegistrationType.HOUSEHOLD_CONVERSION
            and self.household_conversion_data is None):
            raise ValueError(
                "household_conversion_data required when "
                "registration_type='HOUSEHOLD_CONVERSION'"
            )
        return self

    @model_validator(mode="after")
    def validate_household_conversion_data_not_needed(self):
        """
        PROC-011: Standard registration should not include conversion data.
        """
        if (self.registration_type == RegistrationType.NEW_ENTERPRISE
            and self.household_conversion_data is not None):
            # Warning: conversion data ignored for standard registration
            self.household_conversion_data = None
        return self

    # ------------------------------------------------------------------
    # CONTRACT VALIDATORS (enforced for contract/unit tests). These are
    # skipped during API request parsing by setting context {"api_mode": True}.
    # ------------------------------------------------------------------
    @staticmethod
    def _api_mode(info) -> bool:
        return bool(getattr(info, "context", None) and info.context.get("api_mode"))

    @field_validator("authentication_data")
    @classmethod
    def validate_authentication_for_electronic(cls, v, info):
        if cls._api_mode(info):
            return v
        submission_method = info.data.get("submission_method")
        if submission_method == SubmissionMethod.ELECTRONIC and v is None:
            raise ValueError("authentication_data required for ELECTRONIC submission_method")
        return v

    @field_validator("beneficial_owners")
    @classmethod
    def validate_beneficial_owners_max_count(cls, v, info):
        if cls._api_mode(info):
            return v
        if v and len(v) > 20:
            raise ValueError("Maximum 20 beneficial owners allowed")
        return v

    @field_validator("beneficial_owners")
    @classmethod
    def validate_beneficial_owners_no_duplicates(cls, v, info):
        if cls._api_mode(info):
            return v
        if v:
            citizen_ids = [owner.citizen_id for owner in v]
            if len(citizen_ids) != len(set(citizen_ids)):
                raise ValueError("Duplicate citizen_id values not allowed")
        return v

    @field_validator("beneficial_owners")
    @classmethod
    def validate_beneficial_owners_total(cls, v, info):
        if cls._api_mode(info):
            return v
        if v:
            total = sum(owner.ownership_percentage for owner in v)
            if total < Decimal("25.00") or total > Decimal("100.00"):
                raise ValueError(f"Total beneficial ownership ({total}%) must be 25-100%")
        return v

    @field_validator("business_line_level_4_codes")
    @classmethod
    def validate_business_line_codes(cls, v, info):
        if cls._api_mode(info):
            return v
        if v:
            for code in v:
                if not (isinstance(code, str) and len(code) == 4 and code.isdigit()):
                    raise ValueError("business_line_level_4_codes must be 4-digit numeric strings")
        return v


# ============================================================================
# UC-01: RESPONSE MODEL (Post-Validation)
# ============================================================================

class UC01RegistrationResponse(BaseModel):
    """
    UC-01 response after validation and processing.
    Includes system-generated fields.
    """
    model_config = ConfigDict(use_enum_values=False)
    
    registration_id: str
    request_data: UC01RegistrationRequest
    validation_passed: bool
    validation_errors: Optional[List[Dict[str, Any]]] = None
    warnings: Optional[List[str]] = None
    timestamp: datetime
    status: str  # DRAFT, SUBMITTED, UNDER_REVIEW, APPROVED, COMPLETED