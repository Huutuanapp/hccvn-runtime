# ============================================
# File: hccvn-runtime/services/policy-service/app/api/business_routes.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, app.schemas.business_validation, app.services.engine.business_rules
# Imports (VI): fastapi, app.schemas.business_validation, app.services.engine.business_rules
# Functions (EN): validate_registration, validate_amendment, get_rules_summary
# Functions (VI): validate_registration, validate_amendment, get_rules_summary
# Classes (EN): none
# Classes (VI): none
# Variables (EN): router
# Variables (VI): router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/policy-service/app/api/business_routes.py
"""
Business validation API endpoints.
Validates Vietnamese business registration and amendments against Decree 168/2025.
"""
from fastapi import APIRouter, HTTPException
from app.schemas.business_validation import (
    BusinessRegistrationRequest,
    BusinessAmendmentRequest,
    BusinessValidationResponse,
    ValidationSeverity,
)
from app.services.engine.business_rules import BusinessRulesEngine

router = APIRouter(prefix="/api/v1/business", tags=["Business Validation"])

@router.post("/validate/registration", response_model=BusinessValidationResponse)
async def validate_registration(request: BusinessRegistrationRequest):
    """
    Validate business registration request against Vietnamese Decree 168/2025.
    
    Returns validation result with issues (if any) and compliance score.
    """
    engine = BusinessRulesEngine()
    issues = engine.validate_registration(request)
    
    # Check if any ERROR-level issues exist
    has_errors = any(issue.severity == ValidationSeverity.ERROR for issue in issues)
    
    compliance_score = engine.calculate_compliance_score(issues)
    
    return BusinessValidationResponse(
        is_valid=not has_errors,
        issues=issues,
        policy_version=engine.policy_version,
        compliance_score=compliance_score
    )

@router.post("/validate/amendment", response_model=BusinessValidationResponse)
async def validate_amendment(request: BusinessAmendmentRequest):
    """
    Validate business amendment request against Vietnamese Decree 168/2025.
    
    Returns validation result with issues (if any) and compliance score.
    """
    engine = BusinessRulesEngine()
    issues = engine.validate_amendment(request)
    
    # Check if any ERROR-level issues exist
    has_errors = any(issue.severity == ValidationSeverity.ERROR for issue in issues)
    
    compliance_score = engine.calculate_compliance_score(issues)
    
    return BusinessValidationResponse(
        is_valid=not has_errors,
        issues=issues,
        policy_version=engine.policy_version,
        compliance_score=compliance_score
    )

@router.get("/rules/summary")
async def get_rules_summary():
    """
    Get summary of active business validation rules.
    """
    return {
        "policy_version": "2026.01.26",
        "decree_reference": "Decree 168/2025/ND-CP",
        "validation_codes": [
            {
                "code": "VAL-025",
                "name": "Electronic Authentication",
                "severity": "INFO/ERROR",
                "description": "Electronic signature validation for online submissions"
            },
            {
                "code": "VAL-026",
                "name": "Beneficial Owners Disclosure",
                "severity": "WARNING",
                "description": "Beneficial owners disclosure for companies"
            },
            {
                "code": "VAL-027",
                "name": "Business Line Validation",
                "severity": "ERROR",
                "description": "Business lines must match VSIC Level 4 classification"
            },
            {
                "code": "VAL-028",
                "name": "Enterprise Name Validation",
                "severity": "ERROR",
                "description": "Enterprise name must comply with naming regulations"
            },
            {
                "code": "VAL-029",
                "name": "Citizen ID Validation",
                "severity": "ERROR",
                "description": "Citizen ID format validation (9 or 12 digits)"
            },
            {
                "code": "VAL-030",
                "name": "Charter Capital Validation",
                "severity": "ERROR",
                "description": "Charter capital requirements for joint stock companies"
            },
            {
                "code": "VAL-031",
                "name": "Registration ID Format",
                "severity": "ERROR",
                "description": "Registration ID must match REG-YYYYMMDD-XXXXXXXX format"
            },
            {
                "code": "VAL-032",
                "name": "Amendment Type Validation",
                "severity": "ERROR",
                "description": "Amendment type must be one of allowed types"
            },
            {
                "code": "VAL-033",
                "name": "Amendment Changes Validation",
                "severity": "ERROR",
                "description": "Amendment must specify at least one change"
            }
        ],
        "last_updated": "2026-01-26"
    }
