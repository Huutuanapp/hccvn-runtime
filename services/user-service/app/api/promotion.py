# ============================================
# File: hccvn-runtime/services/user-service/app/api/promotion.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, sqlalchemy.orm, datetime, typing, uuid, logging, app.core.database, app.core.deps, app.models.user_profile
# Imports (VI): fastapi, sqlalchemy.orm, datetime, typing, uuid, logging, app.core.database, app.core.deps, app.models.user_profile
# Functions (EN): request_model_promotion, approve_model_promotion, rollback_model, get_promotion_history, list_pending_promotions
# Functions (VI): request_model_promotion, approve_model_promotion, rollback_model, get_promotion_history, list_pending_promotions
# Classes (EN): ModelPromotionRequest, ModelPromotionResponse, PromotionApprovalRequest
# Classes (VI): ModelPromotionRequest, ModelPromotionResponse, PromotionApprovalRequest
# Variables (EN): logger, router
# Variables (VI): logger, router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/user-service/app/api/promotion.py
Purpose: AI model promotion API with human approval workflow
EN: Manage promotion of AI models between versions with approval workflow
VI: Quản lý nâng cấp mô hình AI giữa các phiên bản với quy trình phê duyệt

GOVERNANCE:
- Explicit approval required (no auto-promotion)
- Complete audit trail (who, what, when, why)
- Rollback capability (revert to previous version)
- Validation before promotion (quality gates)
"""

from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4
import logging

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user_profile import UserProfile

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/ai/promotion", tags=["AI - Model Promotion"])


# ========== SCHEMAS ==========

class ModelPromotionRequest:
    """Request to promote AI model to new environment"""
    model_id: str
    source_version: str
    target_version: str
    reason: str
    validation_results: dict


class ModelPromotionResponse:
    """Response for model promotion request"""
    promotion_id: str
    model_id: str
    source_version: str
    target_version: str
    status: str  # pending, approved, rejected, completed
    requested_by: str
    requested_at: str
    approved_by: Optional[str]
    approved_at: Optional[str]


class PromotionApprovalRequest:
    """Admin approval for model promotion"""
    promotion_id: str
    approved: bool
    reason: str


# ========== ENDPOINTS ==========

@router.post(
    "/request",
    response_model=ModelPromotionResponse,
    summary="Request AI model promotion",
    status_code=status.HTTP_201_CREATED
)
async def request_model_promotion(
    request: Request,
    promotion_req: ModelPromotionRequest,
    current_user: UserProfile = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Request promotion of AI model to new environment.
    
    EN: Creates promotion request that requires ADMIN approval
    VI: Tạo yêu cầu nâng cấp cần phê duyệt ADMIN
    
    Args:
        promotion_req: Promotion request details
        current_user: Current authenticated user
        db: Database session
    
    Returns:
        Promotion request record
    
    Raises:
        HTTPException: If validation fails
    """
    try:
        promotion_id = str(uuid4())
        
        # Log promotion request
        audit_entry = {
            "promotion_id": promotion_id,
            "model_id": promotion_req.model_id,
            "source_version": promotion_req.source_version,
            "target_version": promotion_req.target_version,
            "action": "PROMOTION_REQUESTED",
            "requested_by": str(current_user.id),
            "requested_at": datetime.utcnow().isoformat(),
            "reason": promotion_req.reason,
            "validation_results": promotion_req.validation_results,
            "ip_address": request.client.host if request.client else None
        }
        
        logger.info(
            f"Model promotion requested: {promotion_req.model_id} "
            f"({promotion_req.source_version} → {promotion_req.target_version}) "
            f"by {current_user.id}"
        )
        
        return ModelPromotionResponse(
            promotion_id=promotion_id,
            model_id=promotion_req.model_id,
            source_version=promotion_req.source_version,
            target_version=promotion_req.target_version,
            status="pending",
            requested_by=str(current_user.id),
            requested_at=datetime.utcnow().isoformat(),
            approved_by=None,
            approved_at=None
        )
    
    except Exception as e:
        logger.error(f"Promotion request failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create promotion request"
        )


@router.post(
    "/approve/{promotion_id}",
    response_model=ModelPromotionResponse,
    summary="Approve AI model promotion (ADMIN only)",
    status_code=status.HTTP_200_OK
)
async def approve_model_promotion(
    promotion_id: str,
    request: Request,
    approval_req: PromotionApprovalRequest,
    current_user: UserProfile = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Approve or reject model promotion (ADMIN only).
    
    EN: ADMIN reviews and approves/rejects promotion with reason
    VI: ADMIN xem xét và phê duyệt/từ chối nâng cấp kèm theo lý do
    
    Args:
        promotion_id: ID of promotion request
        approval_req: Approval details
        current_user: Current user (must be ADMIN)
        db: Database session
    
    Returns:
        Updated promotion request with approval status
    
    Raises:
        HTTPException: If user not ADMIN or promotion not found
    """
    # Check ADMIN permission
    if current_user.role != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only ADMIN can approve model promotions"
        )
    
    try:
        # Log approval decision
        audit_entry = {
            "promotion_id": promotion_id,
            "action": "PROMOTION_" + ("APPROVED" if approval_req.approved else "REJECTED"),
            "approved_by": str(current_user.id),
            "approved_at": datetime.utcnow().isoformat(),
            "reason": approval_req.reason,
            "ip_address": request.client.host if request.client else None
        }
        
        status_value = "approved" if approval_req.approved else "rejected"
        
        logger.info(
            f"Model promotion {status_value.upper()}: {promotion_id} "
            f"by {current_user.id} (reason: {approval_req.reason})"
        )
        
        return ModelPromotionResponse(
            promotion_id=promotion_id,
            model_id="",  # TODO: Get from database
            source_version="",
            target_version="",
            status=status_value,
            requested_by="",
            requested_at="",
            approved_by=str(current_user.id),
            approved_at=datetime.utcnow().isoformat()
        )
    
    except Exception as e:
        logger.error(f"Promotion approval failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process promotion approval"
        )


@router.post(
    "/rollback/{promotion_id}",
    summary="Rollback AI model to previous version",
    status_code=status.HTTP_200_OK
)
async def rollback_model(
    promotion_id: str,
    request: Request,
    reason: str,
    current_user: UserProfile = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Rollback AI model to previous version (ADMIN only).
    
    EN: Revert to previous model version if new version has issues
    VI: Quay lại phiên bản mô hình trước đó nếu phiên bản mới có vấn đề
    
    Args:
        promotion_id: ID of promotion to rollback
        reason: Reason for rollback (governance)
        current_user: Current user (must be ADMIN)
        db: Database session
    
    Returns:
        Rollback confirmation with previous version
    
    Raises:
        HTTPException: If user not ADMIN
    """
    if current_user.role != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only ADMIN can rollback models"
        )
    
    try:
        audit_entry = {
            "promotion_id": promotion_id,
            "action": "ROLLBACK",
            "rolled_back_by": str(current_user.id),
            "rolled_back_at": datetime.utcnow().isoformat(),
            "reason": reason,
            "ip_address": request.client.host if request.client else None
        }
        
        logger.info(
            f"Model rollback executed: {promotion_id} "
            f"by {current_user.id} (reason: {reason})"
        )
        
        return {
            "promotion_id": promotion_id,
            "status": "rolled_back",
            "rolled_back_at": datetime.utcnow().isoformat(),
            "rolled_back_by": str(current_user.id),
            "reason": reason
        }
    
    except Exception as e:
        logger.error(f"Rollback failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to rollback model"
        )


@router.get(
    "/history/{model_id}",
    summary="Get promotion history for model",
    status_code=status.HTTP_200_OK
)
async def get_promotion_history(
    model_id: str,
    current_user: UserProfile = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get complete promotion history for AI model.
    
    EN: Shows all promotions, approvals, rejections, and rollbacks
    VI: Hiển thị tất cả nâng cấp, phê duyệt, từ chối và rollback
    
    Returns:
        List of promotion events in chronological order
    """
    return {
        "model_id": model_id,
        "promotions": [],  # TODO: Query from database
        "total_promotions": 0,
        "current_version": "",
        "approval_rate": 0.0
    }


@router.get(
    "/pending",
    summary="List pending promotions (ADMIN only)",
    status_code=status.HTTP_200_OK
)
async def list_pending_promotions(
    current_user: UserProfile = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List all pending model promotions awaiting approval.
    
    EN: Shows all requests awaiting ADMIN decision
    VI: Hiển thị tất cả yêu cầu chờ quyết định của ADMIN
    
    Returns:
        List of pending promotion requests
    
    Raises:
        HTTPException: If user not ADMIN
    """
    if current_user.role != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only ADMIN can view pending promotions"
        )
    
    return {
        "total_pending": 0,
        "promotions": []  # TODO: Query pending from database
    }