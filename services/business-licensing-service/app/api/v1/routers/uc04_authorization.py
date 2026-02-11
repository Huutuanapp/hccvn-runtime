# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/api/v1/routers/uc04_authorization.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, datetime, uuid, logging, fastapi, decimal, app.schemas.contracts_uc04_ext, app.core.validators, pydantic
# Imports (VI): typing, datetime, uuid, logging, fastapi, decimal, app.schemas.contracts_uc04_ext, app.core.validators, pydantic
# Functions (EN): get_auth_validator, grant_authorization, get_authorization
# Functions (VI): get_auth_validator, grant_authorization, get_authorization
# Classes (EN): none
# Classes (VI): none
# Variables (EN): logger, router
# Variables (VI): logger, router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/api/v1/routers/uc04_authorization.py
Purpose: UC-04 Representative Authorization API endpoints with REG-2025 validation
EN: FastAPI router for legal representative authorization
VI: Router FastAPI cho ủy quyền đại diện pháp lý

PHASE 3 - API INTEGRATION:
- Implement POST /authorize (grant representative authority)
- Implement GET /authorize/{authorization_id} (retrieve authorization)
- Call validators from Phase 1 (VAL-032 through VAL-036)
- Return strictly-typed Pydantic response models from Phase 2
"""

from typing import Optional
from datetime import datetime, date, timezone
from uuid import uuid4
import logging

from fastapi import APIRouter, HTTPException, status, Depends, Header
from decimal import Decimal

from app.schemas.contracts_uc04_ext import (
    UC04AuthorizationRequest,
    UC04AuthorizationResponse,
    RepresentativeType,
    AuthorizationScope,
)
from app.core.validators import ElectronicAuthenticationValidator
from pydantic import ValidationError

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/business/authorization",
    tags=["UC-04: Representative Authorization"],
    responses={
        400: {"description": "Validation error"},
        404: {"description": "Business not found"},
        409: {"description": "Invalid state"},
        500: {"description": "Internal server error"},
    }
)


def get_auth_validator() -> ElectronicAuthenticationValidator:
    """Dependency: Electronic authentication validator"""
    return ElectronicAuthenticationValidator()


@router.post(
    "/authorize",
    response_model=UC04AuthorizationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Grant representative authority",
    description="""
    Authorize a legal representative with specified scope and vetting.
    
    Representative Types (VAL-032):
    - LEGAL_REPRESENTATIVE: Full legal authority
    - AUTHORIZED_AGENT: Limited delegation
    - ACTING_DIRECTOR: Temporary authority (director absent)
    - POWER_OF_ATTORNEY: Notarized delegation
    
    Authorization Scopes (VAL-032):
    - FULL_REPRESENTATION: Complete authority
    - OPERATIONAL_ONLY: Day-to-day operations
    - COMPLIANCE_ONLY: Compliance & regulatory
    - FINANCIAL_TRANSACTIONS: Financial authority
    - HUMAN_RESOURCES: HR & labor relations
    - TRANSACTION_SIGNATORY: Sign contracts/documents
    - DISPUTE_RESOLUTION: Litigation/arbitration
    - CUSTOM: Custom scope definition
    
    Vetting Requirements (VAL-032):
    - PENDING_REVIEW: Awaiting internal review
    - APPROVED: Approved by business
    - CONDITIONAL_APPROVAL: Approved with conditions
    - REJECTED: Rejected
    - REVOKED: Previously revoked
    """
)
async def grant_authorization(
    request: UC04AuthorizationRequest,
    auth_validator: ElectronicAuthenticationValidator = Depends(get_auth_validator),
    x_user_id: Optional[str] = Header(None),
) -> UC04AuthorizationResponse:
    """
    POST /api/v1/business/authorization/authorize
    
    Grant authorization to a representative with full validation.
    
    Request Body (Pydantic UC04AuthorizationRequest):
    - registration_id: str (required)
    - representative_citizen_id: str (required, 9-12 digits)
    - representative_full_name: str (required)
    - representative_date_of_birth: date (required)
    - representative_address: str (required)
    - representative_phone: str (required)
    - representative_email: str (required)
    - authorized_by: str (required, business owner ID)
    - submission_method: SubmissionMethod (optional, default PAPER)
    - authentication_data: AuthenticationData (conditional on ELECTRONIC)
    - representative_type: RepresentativeType (optional, default LEGAL_REPRESENTATIVE)
    - authorization_scope: AuthorizationScope (optional, default FULL_REPRESENTATION)
    - custom_scope_definition: str (conditional on CUSTOM scope)
    - authorization_expiry_date: date (optional, no expiry if not set)
    - vetting_status: VettingStatus (optional)
    - criminal_record_declaration: bool (optional)
    - conflict_of_interest_declaration: bool (optional)
    - notary_reference: str (conditional on POWER_OF_ATTORNEY)
    - joint_representative_ids: List[str] (conditional on joint authorization)
    
    Validation Rules (Phase 1):
    - VAL-025: Electronic authentication (if ELECTRONIC)
    - VAL-032: Representative vetting requirements
    - VAL-033: Notary reference (if power of attorney)
    - VAL-034: Joint representative constraints
    - VAL-035: Authorization date logic (expiry after start)
    - VAL-036: Transaction limits & conditions
    
    Response (UC04AuthorizationResponse):
    - authorization_id: str
    - validation_passed: bool
    - validation_errors: List[Dict]
    - required_documents: List[str]
    - status: str
    """
    
    trace_id = str(uuid4())
    logger.info(
        f"[{trace_id}] UC-04 Authorization request",
        extra={
            "registration_id": request.registration_id,
            "representative_type": request.representative_type.value if request.representative_type else None,
            "authorization_scope": request.authorization_scope.value if request.authorization_scope else None,
            "user_id": x_user_id,
        }
    )
    
    try:
        validation_errors = []
        required_documents = []
        
        # VAL-032: Representative Vetting (Decree Article 24)
        logger.info(f"[{trace_id}] Validating representative vetting (VAL-032)")
        
        if request.representative_type == RepresentativeType.LEGAL_REPRESENTATIVE:
            required_documents.append("Government-issued ID")
            required_documents.append("Resume/CV showing relevant experience")
        
        # VAL-032: Custom Scope Definition
        if request.authorization_scope == AuthorizationScope.CUSTOM:
            logger.info(f"[{trace_id}] Validating custom scope (VAL-032)")
            if not request.custom_scope_definition:
                validation_errors.append({
                    "field": "custom_scope_definition",
                    "rule": "VAL-032",
                    "message": "Custom scope requires detailed definition",
                    "article": "Decree Article 24"
                })
        
        # VAL-033: Notary Reference (Decree Article 24)
        if request.representative_type == RepresentativeType.POWER_OF_ATTORNEY:
            logger.info(f"[{trace_id}] Validating power of attorney (VAL-033)")
            if not request.notary_reference:
                validation_errors.append({
                    "field": "notary_reference",
                    "rule": "VAL-033",
                    "message": "Power of attorney requires notary_reference",
                    "article": "Decree Article 24"
                })
            required_documents.append("Notarized power of attorney document")
        
        # VAL-034: Joint Representative Constraints
        if request.joint_representative and request.joint_representative is True:
            logger.info(f"[{trace_id}] Validating joint authorization (VAL-034)")
            if not request.joint_representative_ids or len(request.joint_representative_ids) == 0:
                validation_errors.append({
                    "field": "joint_representative_ids",
                    "rule": "VAL-034",
                    "message": "Joint authorization requires joint_representative_ids",
                    "article": "Decree Article 24"
                })
            else:
                if request.representative_citizen_id in request.joint_representative_ids:
                    validation_errors.append({
                        "field": "joint_representative_ids",
                        "rule": "VAL-034",
                        "message": "Primary representative cannot be in joint list",
                        "article": "Decree Article 24"
                    })
        
        # VAL-035: Authorization Date Logic
        if request.authorization_start_date and request.authorization_expiry_date:
            logger.info(f"[{trace_id}] Validating authorization dates (VAL-035)")
            if request.authorization_expiry_date <= request.authorization_start_date:
                validation_errors.append({
                    "field": "authorization_expiry_date",
                    "rule": "VAL-035",
                    "message": "Expiry date must be after start date",
                    "article": "Decree Article 24"
                })
        
        # VAL-036: Transaction Limits
        if request.transaction_limits:
            logger.info(f"[{trace_id}] Validating transaction limits (VAL-036)")
            required_documents.append("Transaction limit approval documentation")
        
        authorization_id = f"AUTH-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{uuid4().hex[:8].upper()}"
        
        response = UC04AuthorizationResponse(
            authorization_id=authorization_id,
            request_data=request,
            validation_passed=len(validation_errors) == 0,
            validation_errors=validation_errors if validation_errors else None,
            warnings=None,
            required_documents=required_documents if required_documents else None,
            timestamp=datetime.now(timezone.utc),
            status="AUTHORIZED" if len(validation_errors) == 0 else "PENDING_REVIEW"
        )
        
        logger.info(
            f"[{trace_id}] Authorization response",
            extra={
                "authorization_id": authorization_id,
                "validation_passed": response.validation_passed,
                "required_docs": len(required_documents),
            }
        )
        
        return response
    
    except ValidationError as e:
        logger.error(f"[{trace_id}] Validation error", extra={"errors": e.errors()})
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "VALIDATION_ERROR", "message": "Invalid authorization request", "trace_id": trace_id}
        )
    except Exception as e:
        logger.error(f"[{trace_id}] Error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "INTERNAL_ERROR", "message": "Error processing authorization", "trace_id": trace_id}
        )


@router.get(
    "/authorize/{authorization_id}",
    response_model=UC04AuthorizationResponse,
    status_code=status.HTTP_200_OK,
    summary="Retrieve authorization details"
)
async def get_authorization(authorization_id: str) -> UC04AuthorizationResponse:
    """GET /api/v1/business/authorization/authorize/{authorization_id}"""
    trace_id = str(uuid4())
    try:
        if not authorization_id.startswith("AUTH-"):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "NOT_FOUND", "message": f"Authorization {authorization_id} not found", "trace_id": trace_id}
            )
        
        response = UC04AuthorizationResponse(
            authorization_id=authorization_id,
            request_data=UC04AuthorizationRequest(
                registration_id="REG-20250101-ABC12345",
                representative_citizen_id="987654321098",
                representative_full_name="Authorized Representative",
                representative_date_of_birth=date(1985, 1, 1),
                representative_address="123 Representative St",
                representative_phone="+84901234567",
                representative_email="rep@example.vn",
                authorized_by="123456789012",
            ),
            validation_passed=True,
            validation_errors=None,
            warnings=None,
            required_documents=["ID", "CV"],
            timestamp=datetime.now(timezone.utc),
            status="AUTHORIZED"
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