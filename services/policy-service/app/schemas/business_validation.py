# ============================================
# File: hccvn-runtime/services/policy-service/app/schemas/business_validation.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pydantic, typing, enum
# Imports (VI): pydantic, typing, enum
# Functions (EN): none
# Functions (VI): none
# Classes (EN): EnterpriseType, SubmissionMethod, ValidationSeverity, ValidationIssue, BusinessRegistrationRequest, BusinessAmendmentRequest, BusinessValidationResponse
# Classes (VI): EnterpriseType, SubmissionMethod, ValidationSeverity, ValidationIssue, BusinessRegistrationRequest, BusinessAmendmentRequest, BusinessValidationResponse
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/policy-service/app/schemas/business_validation.py
"""
Business registration validation schemas.
Aligned with Vietnamese Decree 168/2025/ND-CP.
"""
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
from enum import Enum

class EnterpriseType(str, Enum):
    COMPANY_LIMITED_LIABILITY = "COMPANY_LIMITED_LIABILITY"
    JOINT_STOCK_COMPANY = "JOINT_STOCK_COMPANY"
    PARTNERSHIP = "PARTNERSHIP"
    PRIVATE_ENTERPRISE = "PRIVATE_ENTERPRISE"
    HOUSEHOLD_BUSINESS = "HOUSEHOLD_BUSINESS"

class SubmissionMethod(str, Enum):
    PAPER = "PAPER"
    ONLINE = "ONLINE"
    ONLINE_EKYC = "ONLINE_EKYC"

class ValidationSeverity(str, Enum):
    ERROR = "ERROR"
    WARNING = "WARNING"
    INFO = "INFO"

class ValidationIssue(BaseModel):
    """Individual validation issue."""
    code: str = Field(..., description="Validation code (e.g., VAL-025)")
    field: Optional[str] = Field(None, description="Field name that failed validation")
    message: str = Field(..., description="Human-readable validation message")
    severity: ValidationSeverity = Field(..., description="Severity level")
    decree_reference: Optional[str] = Field(None, description="Legal decree reference")

class BusinessRegistrationRequest(BaseModel):
    """Business registration validation request."""
    enterprise_name: str = Field(..., min_length=1, max_length=255)
    enterprise_type: EnterpriseType
    registered_address: str = Field(..., min_length=10)
    responsible_person_citizen_id: str = Field(..., min_length=9, max_length=15)
    submission_method: SubmissionMethod
    business_line_level_4_validated: bool = Field(default=False)
    
    # Optional fields for enhanced validation
    electronic_signature: Optional[str] = None
    # Accept arbitrary owner attributes (name, citizen_id, ownership_percent, etc.)
    beneficial_owners: Optional[List[Dict[str, Any]]] = None
    business_lines: Optional[List[str]] = None
    charter_capital: Optional[float] = None

class BusinessAmendmentRequest(BaseModel):
    """Business amendment validation request."""
    registration_id: str = Field(..., pattern=r"^REG-\d{8}-[A-F0-9]{8}$")
    amendment_type: str
    changes: Dict[str, Any]
    submission_method: SubmissionMethod

class BusinessValidationResponse(BaseModel):
    """Business validation response."""
    is_valid: bool = Field(..., description="Overall validation result")
    issues: List[ValidationIssue] = Field(default_factory=list, description="List of validation issues")
    policy_version: str = Field(..., description="Policy version used for validation")
    compliance_score: Optional[float] = Field(None, description="Compliance score 0.0-1.0")
    
    class Config:
        json_schema_extra = {
            "example": {
                "is_valid": True,
                "issues": [
                    {
                        "code": "VAL-025",
                        "field": "electronic_signature",
                        "message": "Electronic signature recommended for faster processing",
                        "severity": "INFO",
                        "decree_reference": "Decree 168/2025 Article 15"
                    }
                ],
                "policy_version": "2026.01.26",
                "compliance_score": 0.95
            }
        }