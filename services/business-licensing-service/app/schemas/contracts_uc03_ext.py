# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/schemas/contracts_uc03_ext.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, datetime, pydantic, decimal, enum, contracts_uc01_ext
# Imports (VI): typing, datetime, pydantic, decimal, enum, contracts_uc01_ext
# Functions (EN): none
# Functions (VI): none
# Classes (EN): TerminationReason, DebtSettlementStatus, AssetHandlingMethod, LabourUnwindingStatus, UC03TerminationRequest, UC03TerminationResponse
# Classes (VI): TerminationReason, DebtSettlementStatus, AssetHandlingMethod, LabourUnwindingStatus, UC03TerminationRequest, UC03TerminationResponse
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/schemas/contracts_uc03_ext.py
Purpose: Pydantic data models for UC-03 (Business Termination) with REG-2025 extensions
EN: Extended data contracts with REG-2025 validation rules for business dissolution
VI: Hợp đồng dữ liệu mở rộng cho chấm dứt hoạt động kinh doanh

BACKWARD COMPATIBILITY:
- All new fields OPTIONAL
- Termination without detailed financial info remains valid
- Debt settlement proof optional unless required by regulation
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


class TerminationReason(str, Enum):
    """Termination reasons per Decree Article 29 & Decision 1549/2006"""
    VOLUNTARY = "VOLUNTARY"  # Backward compatibility name used in tests
    BUSINESS_FAILURE = "BUSINESS_FAILURE"  # Business not viable
    VOLUNTARY_DISSOLUTION = "VOLUNTARY_DISSOLUTION"  # Owner decision
    MERGER_CONSOLIDATION = "MERGER_CONSOLIDATION"  # Merged into another
    LEGAL_DISSOLUTION = "LEGAL_DISSOLUTION"  # Court order
    ADMINISTRATIVE_DISSOLUTION = "ADMINISTRATIVE_DISSOLUTION"  # Regulatory order
    BANKRUPTCY = "BANKRUPTCY"  # Bankruptcy proceeding
    LICENSE_REVOCATION = "LICENSE_REVOCATION"  # License revoked
    CONVERSION = "CONVERSION"  # Converted to household business or cooperative


class DebtSettlementStatus(str, Enum):
    """Debt settlement status per Decree Article 121"""
    ALL_SETTLED = "ALL_SETTLED"  # All debts settled
    PAYMENT_PLAN = "PAYMENT_PLAN"  # Under payment plan
    DISPUTED = "DISPUTED"  # Under dispute
    CREDITOR_AGREEMENT = "CREDITOR_AGREEMENT"  # Creditors agreed to process
    NOT_APPLICABLE = "NOT_APPLICABLE"  # No debts


class AssetHandlingMethod(str, Enum):
    """How assets are being handled per tax/labor law"""
    DISTRIBUTION_TO_OWNERS = "DISTRIBUTION_TO_OWNERS"  # To shareholders/owners
    ASSET_SALE = "ASSET_SALE"  # Sold as going concern or parts
    TRANSFER = "TRANSFER"  # Transferred to successor entity
    LIQUIDATION = "LIQUIDATION"  # Liquidated
    OTHER = "OTHER"  # Other method


class LabourUnwindingStatus(str, Enum):
    """Labour contract status per Labor Code"""
    ALL_SETTLED = "ALL_SETTLED"  # All labor obligations settled
    SEVERANCE_CALCULATED = "SEVERANCE_CALCULATED"  # Severance calculated
    AWAITING_PAYMENT = "AWAITING_PAYMENT"  # Awaiting severance payment
    DISPUTE_FILED = "DISPUTE_FILED"  # Dispute filed with labor authority
    TRANSFERRED = "TRANSFERRED"  # Transferred to successor


class UC03TerminationRequest(BaseModel):
    """
    UC-03 Business Termination - Extended Data Contract
    
    Baseline: Standard termination fields (dissolution_date, reason)
    Extensions: REG-2025 fields (termination_reason VAL-028, financial status, asset handling)
    
    BACKWARD COMPATIBILITY:
    - submission_method: Optional (defaults to PAPER)
    - authentication_data: Conditional on ELECTRONIC submission
    - debt_settlement: Optional (defaults to NOT_APPLICABLE)
    - tax_clearance: Optional (no requirement specified in baseline)
    """

    # ========== BASELINE FIELDS ==========
    registration_id: str = Field(
        ...,
        description="Enterprise registration ID being terminated"
    )
    dissolution_date: date = Field(
        ...,
        description="Effective date of dissolution per Decision 1549/2006"
    )
    dissolution_type: Optional[str] = Field(
        default="VOLUNTARY",
        description="Dissolution type: VOLUNTARY, LEGAL, ADMINISTRATIVE"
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

    # Termination reason (VAL-028)
    termination_reason: Optional[TerminationReason] = Field(
        default=TerminationReason.VOLUNTARY_DISSOLUTION,
        description="Decree Article 29: Specific reason for termination"
    )
    termination_reason_detail: Optional[str] = Field(
        default=None,
        description="Additional explanation for termination reason"
    )

    # Financial & Tax Status (VAL-029)
    outstanding_debt: Optional[Decimal] = Field(
        default=None,
        description="Total outstanding debt (if any)"
    )
    debt_settlement_status: Optional[DebtSettlementStatus] = Field(
        default=DebtSettlementStatus.NOT_APPLICABLE,
        description="Decree Article 121: Debt settlement status"
    )
    debt_settlement_plan: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Plan for settling outstanding debts"
    )
    tax_clearance_certificate: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Tax clearance certificate from local tax authority"
    )
    tax_clearance_date: Optional[date] = Field(
        default=None,
        description="Date tax clearance was issued (used to compute freshness)"
    )
    tax_clearance_freshness_days: Optional[int] = Field(
        default=None,
        description="Days since tax clearance issued (max 30 days old)"
    )
    outstanding_tax_debt: Optional[Decimal] = Field(
        default=None,
        description="Outstanding tax debt amount if any"
    )

    # Labour & Social Obligations (VAL-030)
    labour_obligation_status: Optional[LabourUnwindingStatus] = Field(
        default=LabourUnwindingStatus.ALL_SETTLED,
        description="Labor Code Article 42-45: Labor obligation settlement status"
    )
    number_of_employees: Optional[int] = Field(
        default=None,
        description="Current number of employees to be unwound"
    )
    severance_payment_status: Optional[str] = Field(
        default=None,
        description="Status of severance payment calculation/processing"
    )
    social_insurance_status: Optional[str] = Field(
        default=None,
        description="Social insurance contribution settlement status"
    )

    # Asset Handling
    asset_handling_method: Optional[AssetHandlingMethod] = Field(
        default=None,
        description="How assets are being handled upon dissolution"
    )
    successor_entity_id: Optional[str] = Field(
        default=None,
        description="Registration ID of successor entity if applicable"
    )
    asset_valuation: Optional[Decimal] = Field(
        default=None,
        description="Total asset valuation for liquidation"
    )

    # Legal & Court Details
    bankruptcy_filing_date: Optional[date] = Field(
        default=None,
        description="If termination due to bankruptcy"
    )
    court_decision_number: Optional[str] = Field(
        default=None,
        description="Court decision number if applicable"
    )
    court_decision_date: Optional[date] = Field(
        default=None,
        description="Date of court decision"
    )

    # ========== METADATA ==========
    submitted_by: str = Field(
        ...,
        description="Person submitting termination (representative or authorized)"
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

class UC03TerminationResponse(BaseModel):
    """UC-03 response with validation results"""
    termination_id: str
    request_data: UC03TerminationRequest
    validation_passed: bool
    validation_errors: Optional[List[Dict[str, Any]]] = None
    warnings: Optional[List[str]] = None
    checklist_items: Optional[List[str]] = None  # Required documents/actions
    timestamp: datetime
    status: str