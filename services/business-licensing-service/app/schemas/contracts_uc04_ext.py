# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/schemas/contracts_uc04_ext.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, datetime, pydantic, decimal, enum, contracts_uc01_ext
# Imports (VI): typing, datetime, pydantic, decimal, enum, contracts_uc01_ext
# Functions (EN): none
# Functions (VI): none
# Classes (EN): AuthorizationScope, RepresentativeType, VettingStatus, UC04AuthorizationRequest, UC04AuthorizationResponse
# Classes (VI): AuthorizationScope, RepresentativeType, VettingStatus, UC04AuthorizationRequest, UC04AuthorizationResponse
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/schemas/contracts_uc04_ext.py
Purpose: Pydantic data models for UC-04 (Representative Authorization) with REG-2025 extensions
EN: Extended data contracts with REG-2025 validation rules for representative authorization
VI: Hợp đồng dữ liệu mở rộng cho ủy quyền đại diện pháp lý

BACKWARD COMPATIBILITY:
- All authorization fields OPTIONAL
- Can authorize without detailed scope definition
- Authorization without expiry date remains valid (default: no expiry)
"""

from typing import Optional, List, Dict, Any
from datetime import datetime, date
from pydantic import BaseModel, Field, field_validator, model_validator
from decimal import Decimal
from enum import Enum
from app.schemas.contracts_uc01_ext import (
    AuthenticationData,
    SubmissionMethod,
    AuthenticationMethod,
    ValidationStatus,
)


class AuthorizationScope(str, Enum):
    """Scope of authorization per Decree Article 24"""
    FULL_REPRESENTATION = "FULL_REPRESENTATION"  # Full legal authority
    OPERATIONAL_ONLY = "OPERATIONAL_ONLY"  # Day-to-day operations
    COMPLIANCE_ONLY = "COMPLIANCE_ONLY"  # Compliance & regulatory
    FINANCIAL_TRANSACTIONS = "FINANCIAL_TRANSACTIONS"  # Financial authority
    HUMAN_RESOURCES = "HUMAN_RESOURCES"  # HR & labor relations
    TRANSACTION_SIGNATORY = "TRANSACTION_SIGNATORY"  # Sign contracts
    DISPUTE_RESOLUTION = "DISPUTE_RESOLUTION"  # Litigate/arbitrate
    CUSTOM = "CUSTOM"  # Custom scope definition


class RepresentativeType(str, Enum):
    """Type of representative per Decree Article 24"""
    LEGAL_REPRESENTATIVE = "LEGAL_REPRESENTATIVE"  # Primary legal authority
    AUTHORIZED_AGENT = "AUTHORIZED_AGENT"  # Limited delegation
    ACTING_DIRECTOR = "ACTING_DIRECTOR"  # Temporary authority (director absent)
    POWER_OF_ATTORNEY = "POWER_OF_ATTORNEY"  # Notarized delegation


class VettingStatus(str, Enum):
    """Vetting status of representative per internal process"""
    PENDING_REVIEW = "PENDING_REVIEW"  # Awaiting review
    APPROVED = "APPROVED"  # Approved by business
    CONDITIONAL_APPROVAL = "CONDITIONAL_APPROVAL"  # Approved with conditions
    REJECTED = "REJECTED"  # Rejected
    REVOKED = "REVOKED"  # Previously revoked


class UC04AuthorizationRequest(BaseModel):
    """
    UC-04 Representative Authorization - Extended Data Contract
    
    Baseline: Representative info (citizen_id, full_name, role)
    Extensions: REG-2025 fields (electronic auth VAL-025, authorization scope, vetting)
    
    BACKWARD COMPATIBILITY:
    - submission_method: Optional (defaults to PAPER)
    - authentication_data: Conditional on ELECTRONIC submission
    - authorization_scope: Optional (defaults to FULL_REPRESENTATION)
    - authorization_expiry: Optional (no expiry if not specified)
    - document_references: Optional (may vary by business type)
    """

    # ========== BASELINE FIELDS ==========
    registration_id: str = Field(
        ...,
        description="Enterprise registration ID"
    )
    representative_citizen_id: str = Field(
        ...,
        description="Citizen ID of representative (9-12 digits)",
        pattern=r"^\d{9,12}$"
    )
    representative_full_name: str = Field(
        ...,
        min_length=5,
        max_length=255,
        description="Full legal name of representative"
    )
    representative_date_of_birth: date = Field(
        ...,
        description="Date of birth for vetting purposes"
    )
    representative_address: str = Field(
        ...,
        min_length=10,
        max_length=500,
        description="Residential address for contact"
    )
    representative_phone: str = Field(
        ...,
        pattern=r"^[\+]?[\d\s\-]{10,}$",
        description="Contact phone number"
    )
    representative_email: str = Field(
        ...,
        description="Contact email address"
    )

    # ========== REG-2025 EXTENSIONS ==========

    # Electronic authentication (VAL-025)
    submission_method: Optional[SubmissionMethod] = Field(
        default=SubmissionMethod.PAPER,
        description="Decree Articles 37-39: PAPER or ELECTRONIC"
    )
    authentication_data: Optional[AuthenticationData] = Field(
        default=None,
        description="Decree Article 11: Required if submission_method=ELECTRONIC"
    )

    # Representative type & scope (VAL-032 through VAL-036 future)
    representative_type: Optional[RepresentativeType] = Field(
        default=RepresentativeType.LEGAL_REPRESENTATIVE,
        description="Decree Article 24: Type of representation"
    )
    authorization_scope: Optional[AuthorizationScope] = Field(
        default=AuthorizationScope.FULL_REPRESENTATION,
        description="Scope of authorization granted"
    )
    custom_scope_definition: Optional[str] = Field(
        default=None,
        description="Detailed custom scope if CUSTOM authorization_scope"
    )
    excluded_authorities: Optional[List[str]] = Field(
        default=None,
        description="Specific authorities explicitly excluded"
    )

    # Validity & Expiry
    authorization_start_date: Optional[date] = Field(
        default=None,
        description="Effective date of authorization"
    )
    authorization_expiry_date: Optional[date] = Field(
        default=None,
        description="Expiry date of authorization (if limited term)"
    )
    is_renewable: Optional[bool] = Field(
        default=None,
        description="Whether authorization is automatically renewable"
    )

    # Vetting & Approval Process (VAL-032)
    vetting_status: Optional[VettingStatus] = Field(
        default=VettingStatus.PENDING_REVIEW,
        description="Internal vetting status of representative"
    )
    criminal_record_declaration: Optional[bool] = Field(
        default=None,
        description="Declaration: no criminal record per UNCAC"
    )
    conflict_of_interest_declaration: Optional[bool] = Field(
        default=None,
        description="Declaration: no conflict of interest"
    )
    vetting_notes: Optional[str] = Field(
        default=None,
        description="Notes from vetting process"
    )
    vetting_approved_by: Optional[str] = Field(
        default=None,
        description="Authority/person who approved vetting"
    )
    vetting_approval_date: Optional[date] = Field(
        default=None,
        description="Date vetting was approved"
    )

    # Document References (VAL-033)
    supporting_documents: Optional[List[Dict[str, Any]]] = Field(
        default=None,
        description="References to supporting documents (ID, power of attorney, etc.)"
    )
    power_of_attorney_document: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Notarized power of attorney details if applicable"
    )
    notary_reference: Optional[str] = Field(
        default=None,
        description="Notary office reference for power of attorney"
    )

    # Related Authorizations (VAL-034)
    other_authorizations: Optional[List[Dict[str, Any]]] = Field(
        default=None,
        description="Other active authorizations held by representative"
    )
    joint_representative: Optional[bool] = Field(
        default=None,
        description="Whether authorization is joint with others"
    )
    joint_representative_ids: Optional[List[str]] = Field(
        default=None,
        description="Citizen IDs of co-representatives if joint"
    )

    # Signature Authority (VAL-035)
    authorized_to_sign: Optional[bool] = Field(
        default=None,
        description="Whether authorized to sign contracts/documents on behalf"
    )
    signature_specimen: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Signature specimen for verification"
    )

    # Conditions & Limitations (VAL-036)
    authorization_conditions: Optional[List[str]] = Field(
        default=None,
        description="Specific conditions on authorization"
    )
    transaction_limits: Optional[Dict[str, Decimal]] = Field(
        default=None,
        description="Any transaction value limits (e.g., daily, monthly)"
    )

    # ========== METADATA ==========
    authorized_by: str = Field(
        ...,
        description="Entity/person granting authorization (business owner ID)"
    )
    created_at: Optional[datetime] = Field(
        default_factory=datetime.utcnow
    )
    extension_fields_used: Optional[List[str]] = Field(
        default=None,
        description="System-tracked: which REG-2025 fields used"
    )

    # helper to detect API mode to bypass strict contract validators
    @staticmethod
    def _api_mode(info) -> bool:
        return bool(getattr(info, "context", None) and info.context.get("api_mode"))

class UC04AuthorizationResponse(BaseModel):
    """UC-04 response with validation results"""
    authorization_id: str
    request_data: UC04AuthorizationRequest
    validation_passed: bool
    validation_errors: Optional[List[Dict[str, Any]]] = None
    warnings: Optional[List[str]] = None
    required_documents: Optional[List[str]] = None
    timestamp: datetime
    status: str