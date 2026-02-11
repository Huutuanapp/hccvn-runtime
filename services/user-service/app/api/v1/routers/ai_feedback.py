# ============================================
# File: hccvn-runtime/services/user-service/app/api/v1/routers/ai_feedback.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, sqlalchemy.orm, uuid, app.core.deps, app.schemas.feedback, app.services.user_service
# Imports (VI): fastapi, sqlalchemy.orm, uuid, app.core.deps, app.schemas.feedback, app.services.user_service
# Functions (EN): submit_feedback
# Functions (VI): submit_feedback
# Classes (EN): none
# Classes (VI): none
# Variables (EN): router
# Variables (VI): router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# =========================================================
# File Path: services/user-service/app/api/v1/routers/ai_feedback.py
# =========================================================
"""
AI Feedback Router (C4-1 FINAL)

EN:
- Capture human feedback for AI learning.
- Append-only learning signals.

VI:
- Thu thập phản hồi người dùng cho học AI.
- Dữ liệu chỉ ghi thêm, không sửa.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from uuid import UUID

from app.core.deps import get_current_user_id, get_current_db_session
from app.schemas.feedback import (
    FeedbackCreateRequest,
    FeedbackResponse,
    FeedbackStatsResponse,
)
from app.services.user_service import UserService

router = APIRouter(
    prefix="/api/v1/ai/feedback",
    tags=["ai-feedback"],
)


@router.post(
    "",
    response_model=FeedbackResponse,
    status_code=status.HTTP_201_CREATED,
    summary="EN: Submit AI feedback | VI: Gửi phản hồi AI",
)
def submit_feedback(
    payload: FeedbackCreateRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_current_db_session),
):
    try:
        service = UserService(db)
        state = service.update_ai_learning_state(
            user_id=user_id,
            rating=payload.rating,
            comment=payload.comment,
            ai_result_id=payload.ai_result_id,
            update_context=payload.metadata,
        )
        return FeedbackResponse(
            record_id=payload.record_id,
            record_type=payload.record_type.value,
            user_id=user_id,
            feedback_label=payload.feedback_label.value,
            confidence=payload.confidence,
            predicted_value=payload.predicted_value,
            correct_value=payload.correct_value,
            notes=payload.notes,
            created_at=state.last_feedback,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to submit AI feedback",
        ) from exc