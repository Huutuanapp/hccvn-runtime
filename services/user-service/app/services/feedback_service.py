# ============================================
# File: hccvn-runtime/services/user-service/app/services/feedback_service.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): datetime, typing, uuid, sqlalchemy.orm, app.schemas.feedback, app.services.audit_trail
# Imports (VI): datetime, typing, uuid, sqlalchemy.orm, app.schemas.feedback, app.services.audit_trail
# Functions (EN): none
# Functions (VI): none
# Classes (EN): FeedbackService
# Classes (VI): FeedbackService
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# =========================================================
# File Path: services/user-service/app/services/feedback_service.py
# =========================================================
"""
Feedback Service (AI Learning Input – C4-2)

EN:
- Handle AI feedback persistence & aggregation.
- Append-only learning signals.
- AUTH-AGNOSTIC (user_id passed from API layer).

VI:
- Xử lý lưu trữ & tổng hợp phản hồi AI.
- Chỉ ghi thêm (append-only).
- KHÔNG biết JWT / gateway.
"""

from datetime import datetime
from typing import Dict
from uuid import UUID

from sqlalchemy.orm import Session

from app.schemas.feedback import (
    FeedbackCreateRequest,
    FeedbackResponse,
    FeedbackListResponse,
    FeedbackStatsResponse,
)
from app.services.audit_trail import log_user_action


class FeedbackService:
    """AI feedback business service"""

    def __init__(self, db: Session):
        self.db = db

    # =====================================================
    # CREATE FEEDBACK (APPEND-ONLY)
    # =====================================================

    def create_feedback(
        self,
        *,
        user_id: UUID,
        payload: FeedbackCreateRequest,
    ) -> FeedbackResponse:
        """
        EN: Persist AI feedback as learning signal.
        VI: Lưu phản hồi AI như tín hiệu học tập.
        """
        feedback = UserFeedback(
            record_id=payload.record_id,
            record_type=payload.record_type.value,
            user_id=user_id,
            feedback_label=payload.feedback_label.value,
            confidence=payload.confidence,
            predicted_value=payload.predicted_value,
            correct_value=payload.correct_value,
            notes=payload.notes,
            created_at=datetime.utcnow(),
        )

        self.db.add(feedback)
        self.db.commit()
        self.db.refresh(feedback)

        log_user_action(
            db=self.db,
            user_id=user_id,
            action_type="ai_feedback_submitted",
            source="api",
            metadata={
                "record_id": payload.record_id,
                "label": payload.feedback_label.value,
            },
        )

        return FeedbackResponse.from_orm(feedback)

    # =====================================================
    # LIST FEEDBACK
    # =====================================================

    def list_feedback(self) -> FeedbackListResponse:
        """
        EN: List feedback (admin/AI use).
        VI: Liệt kê phản hồi (phục vụ AI / quản trị).
        """
        items = (
            self.db.query(UserFeedback)
            .order_by(UserFeedback.created_at.desc())
            .all()
        )

        return FeedbackListResponse(
            total=len(items),
            page=1,
            page_size=len(items),
            items=[FeedbackResponse.from_orm(i) for i in items],
        )

    # =====================================================
    # STATISTICS
    # =====================================================

    def get_statistics(self) -> FeedbackStatsResponse:
        """
        EN: Aggregate feedback statistics.
        VI: Thống kê tổng hợp phản hồi.
        """
        rows = self.db.query(UserFeedback).all()

        by_label: Dict[str, int] = {}
        by_record_type: Dict[str, int] = {}
        total_confidence = 0

        for r in rows:
            by_label[r.feedback_label] = by_label.get(r.feedback_label, 0) + 1
            by_record_type[r.record_type] = by_record_type.get(r.record_type, 0) + 1
            total_confidence += r.confidence

        return FeedbackStatsResponse(
            total_feedback=len(rows),
            by_label=by_label,
            by_record_type=by_record_type,
            average_confidence=(
                total_confidence / len(rows) if rows else 0.0
            ),
            last_feedback_at=max(
                (r.created_at for r in rows), default=None
            ),
        )