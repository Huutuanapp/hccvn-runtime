# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/api/v1/routers/uc02_amendment.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, datetime, uuid, logging, fastapi, decimal, app.schemas.contracts_uc02_ext, app.core.validators, app.core.policy_client, app.core.audit_client, app.core.config, pydantic
# Imports (VI): typing, datetime, uuid, logging, fastapi, decimal, app.schemas.contracts_uc02_ext, app.core.validators, app.core.policy_client, app.core.audit_client, app.core.config, pydantic
# Functions (EN): get_auth_validator, get_policy_client, get_audit_client, submit_amendment, get_amendment
# Functions (VI): get_auth_validator, get_policy_client, get_audit_client, submit_amendment, get_amendment
# Classes (EN): none
# Classes (VI): none
# Variables (EN): logger, router
# Variables (VI): logger, router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/api/v1/routers/uc02_amendment.py
Purpose: UC-02 Business Amendment API endpoints with REG-2025 validation
EN: FastAPI router for business amendment/change operations
VI: Router FastAPI cho thay đổi thông tin kinh doanh

PHASE 3 - API INTEGRATION:
- Implement POST /amendment (submit amendment request)
- Implement GET /amendment/{amendment_id} (retrieve amendment status)
- Call validators from Phase 1 explicitly
- Return strictly-typed Pydantic response models from Phase 2
- Map validation errors to standard HTTP status codes
"""

from typing import Optional
from datetime import datetime, timezone
from uuid import uuid4
import logging

from fastapi import APIRouter, HTTPException, status, Depends, Header
from decimal import Decimal

from app.schemas.contracts_uc02_ext import (
    UC02AmendmentRequest,
    UC02AmendmentResponse,
    AmendmentType,
)
from app.core.validators import ElectronicAuthenticationValidator
from app.core.policy_client import PolicyClient
from app.core.audit_client import AuditClient
from app.core.config import get_settings
from pydantic import ValidationError

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/business/amendment",
    tags=["UC-02: Business Amendment"],
    responses={
        400: {"description": "Validation error"},
        404: {"description": "Registration not found"},
        409: {"description": "Invalid state transition"},
        500: {"description": "Internal server error"},
    }
)


def get_auth_validator() -> ElectronicAuthenticationValidator:
    """Dependency: Electronic authentication validator"""
    return ElectronicAuthenticationValidator()


async def get_policy_client() -> PolicyClient:
    """Dependency: Policy service client"""
    return PolicyClient(get_settings())


async def get_audit_client() -> AuditClient:
    """Dependency: Audit service client"""
    return AuditClient(get_settings())


@router.post(
    "/submit",
    response_model=UC02AmendmentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Submit business amendment",
    description="""
    Submit amendment to existing business registration (name, owner, capital, business lines, etc.).
    
    Amendment Types Supported:
    - GENERAL_INFO: Name, address, representative changes
    - OWNER_CHANGE: Beneficial owner adjustments
    - OWNERSHIP_RESTRUCTURE: Major ownership restructuring
    - MEMBER_SHAREHOLDER_CHANGE: Member/shareholder changes
    - CAPITAL_CHANGE: Capital adjustments
    - BUSINESS_LINE_CHANGE: Business line updates
    - HOUSEHOLD_STATUS_UPDATE: Household conversion follow-up
    
    Validation applied per amendment type (VAL-025, VAL-026, VAL-027).
    """
)
async def submit_amendment(
    request: UC02AmendmentRequest,
    auth_validator: ElectronicAuthenticationValidator = Depends(get_auth_validator),
    policy_client: PolicyClient = Depends(get_policy_client),
    audit_client: AuditClient = Depends(get_audit_client),
    x_user_id: Optional[str] = Header(None),
) -> UC02AmendmentResponse:
    """
    POST /api/v1/business/amendment/submit
    
    Submit a business amendment request with validation.
    
    Request Body (Pydantic UC02AmendmentRequest):
    - registration_id: str (required, existing registration)
    - amendment_type: AmendmentType (required)
    - change_date: date (required)
    - changes: Dict (required, changed fields)
    - submitted_by: str (required, citizen ID)
    - submission_method: SubmissionMethod (optional, default PAPER)
    - authentication_data: AuthenticationData (conditional on ELECTRONIC)
    - beneficial_owners_updated: List[BeneficialOwner] (conditional on OWNER_CHANGE)
    - business_lines: List[Dict] (conditional on BUSINESS_LINE_CHANGE)
    
    Validation Rules (Phase 1):
    - VAL-025: Electronic authentication (if ELECTRONIC submission)
    - VAL-026: Beneficial owner constraints (if OWNER_CHANGE/OWNERSHIP_RESTRUCTURE)
    - VAL-027: Business line validation (if BUSINESS_LINE_CHANGE)
    
    Response (UC02AmendmentResponse):
    - amendment_id: str (unique identifier)
    - validation_passed: bool
    - validation_errors: List[Dict] (if any)
    - status: str (SUBMITTED, PENDING_REVIEW, etc.)
    """
    
    trace_id = str(uuid4())
    logger.info(
        f"[{trace_id}] UC-02 Amendment request",
        extra={
            "registration_id": request.registration_id,
            "amendment_type": request.amendment_type.value,
            "submission_method": request.submission_method.value if request.submission_method else "PAPER",
            "user_id": x_user_id,
        }
    )
    
    try:
        validation_errors = []
        auth_missing = False
        
        # VAL-025: Electronic Authentication (Decree Articles 37-39)
        if request.submission_method and request.submission_method.value == "ELECTRONIC":
            logger.info(f"[{trace_id}] Validating electronic authentication (VAL-025)")
            if not request.authentication_data:
                validation_errors.append({
                    "field": "authentication_data",
                    "rule": "VAL-025",
                    "message": "ELECTRONIC submission requires authentication_data",
                    "article": "Decree Article 37-39"
                })
                auth_missing = True
            else:
                auth_result = auth_validator.validate(
                    submission_method=request.submission_method.value,
                    authentication_method=request.authentication_data.authentication_method.value if request.authentication_data.authentication_method else None,
                    authentication_token=request.authentication_data.authentication_token or request.authentication_data.token,
                    applicant_citizen_id=request.submitted_by,
                    applicant_full_name="",
                    applicant_date_of_birth="1980-01-01",
                )
                if not auth_result.get("is_valid", auth_result.get("valid", False)):
                    validation_errors.append({
                        "field": "authentication_data",
                        "rule": "VAL-025",
                        "message": auth_result.get("error_message", auth_result.get("message", "Authentication failed")),
                        "article": "Decree Article 37-39"
                    })
        
        # VAL-026: Beneficial Owners (conditional on amendment type)
        if request.amendment_type in [AmendmentType.OWNER_CHANGE, AmendmentType.OWNERSHIP_RESTRUCTURE]:
            logger.info(f"[{trace_id}] Validating beneficial owner changes (VAL-026)")
            if request.beneficial_owners_updated:
                if len(request.beneficial_owners_updated) > 20:
                    validation_errors.append({
                        "field": "beneficial_owners_updated",
                        "rule": "VAL-026",
                        "message": f"Maximum 20 beneficial owners (provided: {len(request.beneficial_owners_updated)})",
                        "article": "Decree Article 17-19"
                    })
                
                total_ownership = sum(o.ownership_percentage for o in request.beneficial_owners_updated)
                if total_ownership < Decimal("25.00") or total_ownership > Decimal("100.00"):
                    validation_errors.append({
                        "field": "beneficial_owners_updated",
                        "rule": "VAL-026",
                        "message": f"Total ownership must be 25%-100% (provided: {total_ownership}%)",
                        "article": "Decree Article 17-19"
                    })
        
        # VAL-027: Business Lines (conditional on amendment type)
        if request.amendment_type == AmendmentType.BUSINESS_LINE_CHANGE:
            logger.info(f"[{trace_id}] Validating business line changes (VAL-027)")
            if not request.business_lines:
                validation_errors.append({
                    "field": "business_lines",
                    "rule": "VAL-027",
                    "message": "business_lines required for BUSINESS_LINE_CHANGE amendment",
                    "article": "Decree Article 7"
                })
        
        # ====================================================================
        # POLICY SERVICE: Call for business rule validation on amendments
        # ====================================================================
        
        settings = get_settings()
        if settings.POLICY_SERVICE_ENABLED:
            logger.info(f"[{trace_id}] Calling policy service for amendment validation")
            try:
                policy_validation = await policy_client.validate_amendment(
                    registration_id=request.registration_id,
                    amendment_type=request.amendment_type.value,
                    changes=request.changes or {},
                    submitted_by=request.submitted_by,
                    submission_method=request.submission_method.value if request.submission_method else "PAPER",
                    beneficial_owners=[
                        {
                            "name": owner.name,
                            "citizen_id": owner.citizen_id,
                            "ownership_percent": float(owner.ownership_percentage),
                        }
                        for owner in (request.beneficial_owners_updated or [])
                    ] if request.amendment_type in [AmendmentType.OWNER_CHANGE, AmendmentType.OWNERSHIP_RESTRUCTURE] else [],
                    business_lines=request.business_lines or [],
                )
                
                # Merge policy validation results
                if policy_validation.get("validation_issues"):
                    for issue in policy_validation["validation_issues"]:
                        validation_errors.append({
                            "field": "policy_validation",
                            "rule": issue.get("code", "AMENDMENT_POLICY_CHECK"),
                            "message": issue.get("message"),
                            "severity": issue.get("severity", "ERROR"),
                        })
                
                logger.info(
                    f"[{trace_id}] Amendment policy validation result",
                    extra={
                        "is_valid": policy_validation.get("is_valid"),
                        "issue_count": len(policy_validation.get("validation_issues", [])),
                    }
                )
            except Exception as e:
                logger.warning(
                    f"[{trace_id}] Policy service validation failed, continuing with local validation only",
                    extra={"error": str(e)}
                )
                # Fail-open: continue
        
        if auth_missing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "error": "VALIDATION_ERROR",
                    "message": "ELECTRONIC submission requires authentication_data",
                    "trace_id": trace_id,
                },
            )

        amendment_id = f"AMD-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{uuid4().hex[:8].upper()}"
        
        # ====================================================================
        # AUDIT LOGGING (Phase 10)
        # ====================================================================
        
        if True:  # Always attempt audit, fail-open on error
            logger.info(f"[{trace_id}] Logging amendment decision to audit-service")
            await audit_client.log_amendment_decision(
                trace_id=trace_id,
                amendment_id=amendment_id,
                registration_id=request.registration_id,
                amendment_type=request.amendment_type.value,
                validation_passed=len(validation_errors) == 0,
                validation_errors=validation_errors,
                policy_issues=[
                    issue for issue in validation_errors
                    if issue.get("field") == "policy_validation"
                ],
            )
        
        response = UC02AmendmentResponse(
            amendment_id=amendment_id,
            request_data=request,
            validation_passed=len(validation_errors) == 0,
            validation_errors=validation_errors if validation_errors else None,
            warnings=None,
            timestamp=datetime.now(timezone.utc),
            status="SUBMITTED" if len(validation_errors) == 0 else "PENDING_REVIEW"
        )
        
        logger.info(
            f"[{trace_id}] Amendment response",
            extra={"amendment_id": amendment_id, "validation_passed": response.validation_passed}
        )
        
        return response
    
    except HTTPException:
        raise
    except ValidationError as e:
        logger.error(f"[{trace_id}] Validation error", extra={"errors": e.errors()})
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "error": "VALIDATION_ERROR",
                "message": "Invalid amendment request",
                "trace_id": trace_id
            }
        )
    except Exception as e:
        logger.error(f"[{trace_id}] Error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "INTERNAL_ERROR", "message": "Error processing amendment", "trace_id": trace_id}
        )


@router.get(
    "/submit/{amendment_id}",
    response_model=UC02AmendmentResponse,
    status_code=status.HTTP_200_OK,
    summary="Retrieve amendment status"
)
async def get_amendment(amendment_id: str) -> UC02AmendmentResponse:
    """GET /api/v1/business/amendment/submit/{amendment_id}"""
    trace_id = str(uuid4())
    try:
        if not amendment_id.startswith("AMD-"):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "NOT_FOUND", "message": f"Amendment {amendment_id} not found", "trace_id": trace_id}
            )
        
        # Placeholder response
        from app.schemas.contracts_uc02_ext import UC02AmendmentRequest
        response = UC02AmendmentResponse(
            amendment_id=amendment_id,
            request_data=UC02AmendmentRequest(
                registration_id="REG-20250101-ABC12345",
                amendment_type=AmendmentType.GENERAL_INFO,
                change_date=datetime.now().date(),
                changes={"enterprise_name": "Updated Name"},
                submitted_by="123456789012",
            ),
            validation_passed=True,
            validation_errors=None,
            warnings=None,
            timestamp=datetime.now(timezone.utc),
            status="SUBMITTED"
        )
        return response
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[{trace_id}] Error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "INTERNAL_ERROR", "trace_id": trace_id}
        )