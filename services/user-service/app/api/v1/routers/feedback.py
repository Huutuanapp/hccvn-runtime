# ============================================
# File: hccvn-runtime/services/user-service/app/api/v1/routers/feedback.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, sqlalchemy.orm, uuid, datetime, app.core.deps, app.core.db.session, app.schemas.feedback
# Imports (VI): fastapi, sqlalchemy.orm, uuid, datetime, app.core.deps, app.core.db.session, app.schemas.feedback
# Functions (EN): create_feedback
# Functions (VI): create_feedback
# Classes (EN): none
# Classes (VI): none
# Variables (EN): router
# Variables (VI): router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# =========================================================
# File Path: services/user-service/app/api/v1/routers/feedback.py
# =========================================================
"""
Purpose:
EN:
- Human feedback endpoints (append-only).
- Identity injected from Gateway.

VI:
- API phản hồi con người (chỉ ghi thêm).
- Identity do Gateway gắn.
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from uuid import UUID
from datetime import datetime

from app.core.deps import get_current_user_id
from app.core.db.session import get_db
from app.schemas.feedback import (
    FeedbackCreateRequest,
    FeedbackResponse,
)

router = APIRouter(prefix="/api/v1/feedback", tags=["feedback"])


@router.post("/", response_model=FeedbackResponse, status_code=status.HTTP_201_CREATED)
def create_feedback(
    payload: FeedbackCreateRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    """
    EN: Record human feedback (append-only)
    VI: Ghi nhận phản hồi con người (chỉ ghi thêm)
    """
    feedback = UserFeedback(
        record_id=payload.record_id,
        record_type=payload.record_type.value,
        user_id=user_id,
        feedback_label=payload.feedback_label.value,
        notes=payload.notes,
        created_at=datetime.utcnow(),
    )

    db.add(feedback)
    db.commit()
    db.refresh(feedback)

    return FeedbackResponse.from_orm(feedback)
