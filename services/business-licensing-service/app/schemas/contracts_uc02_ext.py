# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/schemas/contracts_uc02_ext.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, datetime, pydantic, decimal, enum, contracts_uc01_ext
# Imports (VI): typing, datetime, pydantic, decimal, enum, contracts_uc01_ext
# Functions (EN): none
# Functions (VI): none
# Classes (EN): AmendmentType, UC02AmendmentRequest, UC02AmendmentResponse
# Classes (VI): AmendmentType, UC02AmendmentRequest, UC02AmendmentResponse
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/schemas/contracts_uc02_ext.py
Purpose: Pydantic data models for UC-02 (Business Amendment) with REG-2025 extensions
EN: Extended data contracts with REG-2025 validation rules for amendments
VI: Hợp đồng dữ liệu mở rộng cho thay đổi thông tin kinh doanh

BACKWARD COMPATIBILITY:
- All new fields OPTIONAL or CONDITIONAL
- Change requests without beneficial_owners remain valid
- Electronic auth only for ELECTRONIC submissions
- Business line changes only on relevant amendment types
"""

from typing import Optional, List, Dict, Any
from datetime import datetime, date
from pydantic import BaseModel, Field, field_validator, model_validator, ConfigDict
from decimal import Decimal
from enum import Enum
from app.schemas.contracts_uc01_ext import (
    SubmissionMethod,
    AuthenticationMethod,
    AuthenticationData,
    BeneficialOwner,
    ControlMethod,
    ValidationStatus,
)


class AmendmentType(str, Enum):
    """Amendment types per Decree Article 28"""
    GENERAL_INFO = "GENERAL_INFO"  # Name, address, representative
    OWNER_CHANGE = "OWNER_CHANGE"  # Beneficial owner changes
    OWNERSHIP_RESTRUCTURE = "OWNERSHIP_RESTRUCTURE"  # Major restructuring
    MEMBER_SHAREHOLDER_CHANGE = "MEMBER_SHAREHOLDER_CHANGE"  # Member/shareholder changes
    CAPITAL_CHANGE = "CAPITAL_CHANGE"  # Capital adjustments
    BUSINESS_LINE_CHANGE = "BUSINESS_LINE_CHANGE"  # Business line updates
    HOUSEHOLD_STATUS_UPDATE = "HOUSEHOLD_STATUS_UPDATE"  # Household conversion follow-up


class UC02AmendmentRequest(BaseModel):
    """
    UC-02 Business Amendment - Extended Data Contract
    
    Baseline: Standard amendment fields (from business_change_contracts.md)
    Extensions: REG-2025 fields (electronic auth, beneficial owner changes, Level 4 codes)
    
    BACKWARD COMPATIBILITY:
    - submission_method: Optional (defaults to PAPER)
    - authentication_data: Conditional on ELECTRONIC submission
    - beneficial_owners_updated: Conditional on ownership-related changes
    - business_lines: Conditional on BUSINESS_LINE_CHANGE
    """
    
    model_config = ConfigDict(use_enum_values=False, populate_by_name=True)

    # ========== BASELINE FIELDS ==========
    registration_id: str = Field(
        ...,
        description="Existing enterprise registration ID"
    )
    amendment_type: AmendmentType = Field(
        default=AmendmentType.GENERAL_INFO,
        description="Type of amendment"
    )
    change_date: date = Field(
        ...,
        description="Date of change occurrence"
    )
    changes: Dict[str, Any] = Field(
        default_factory=dict,
        description="Changed fields and their new values"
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

    # Beneficial owner changes (VAL-026)
    beneficial_owners_updated: Optional[List[BeneficialOwner]] = Field(
        default=None,
        description="Decree Articles 17-19: Updated beneficial owners if applicable"
    )
    beneficial_owners_change_reason: Optional[str] = Field(
        default=None,
        description="Reason for beneficial owner change"
    )
    previous_beneficial_owners: Optional[List[BeneficialOwner]] = Field(
        default=None,
        description="System-generated: historical snapshot for audit"
    )
    beneficial_owners_validation_status: Optional[ValidationStatus] = Field(
        default=None,
        description="System validation status"
    )

    # Business line changes (VAL-027)
    business_line_level_4_codes: Optional[List[str]] = Field(
        default=None,
        description="Level 4 VSIC codes (4-digit strings like '5812', '5813')"
    )
    business_lines: Optional[List[Dict[str, Any]]] = Field(
        default=None,
        description="Decree Article 7: Updated business lines if applicable"
    )
    business_lines_validation_status: Optional[str] = Field(
        default=None,
        description="VALID_LEVEL_4, LEGACY_LEVEL_3, or INVALID"
    )

    # Household status follow-up
    household_status_updated: Optional[str] = Field(
        default=None,
        description="Updated household status if applicable"
    )

    # ========== METADATA ==========
    submitted_by: Optional[str] = Field(
        default=None,
        description="Amendment submitter (representative or authorized person)"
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

class UC02AmendmentResponse(BaseModel):
    """UC-02 response with validation results"""
    amendment_id: str
    request_data: UC02AmendmentRequest
    validation_passed: bool
    validation_errors: Optional[List[Dict[str, Any]]] = None
    warnings: Optional[List[str]] = None
    timestamp: datetime
    status: str