# ============================================
# File: hccvn-runtime/services/user-service/app/services/ai_learning_service.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): uuid, datetime, sqlalchemy.orm, sqlalchemy.exc, app.models.ai_learning_state, app.schemas.feedback
# Imports (VI): uuid, datetime, sqlalchemy.orm, sqlalchemy.exc, app.models.ai_learning_state, app.schemas.feedback
# Functions (EN): none
# Functions (VI): none
# Classes (EN): AILearningService
# Classes (VI): AILearningService
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/user-service/app/services/ai_learning_service.py
"""
EN:
- Deterministic AI learning state updates.
- No ML inference.
- Mutation only via validated feedback.

VI:
- Cập nhật trạng thái học AI theo luật xác định.
- Không suy luận ML.
- Chỉ mutate qua phản hồi hợp lệ.
"""

from uuid import UUID
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from app.models.ai_learning_state import AILearningState
from app.schemas.feedback import FeedbackCreateRequest


class AILearningService:
    def __init__(self, db: Session):
        self.db = db

    def get_or_create_state(self, user_id: UUID) -> AILearningState:
        state = (
            self.db.query(AILearningState)
            .filter(AILearningState.user_id == user_id)
            .first()
        )
        if state:
            return state

        state = AILearningState(
            user_id=user_id,
            confidence_score=0.5,
            last_feedback=None,
            ai_context={},
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        self.db.add(state)
        self.db.commit()
        self.db.refresh(state)
        return state

    def apply_feedback(
        self, *, user_id: UUID, feedback: FeedbackCreateRequest
    ) -> AILearningState:
        state = self.get_or_create_state(user_id)

        # Deterministic update rule
        state.last_feedback = datetime.utcnow()
        history = state.ai_context.get("feedback_history", [])
        history.append(
            {
                "label": feedback.feedback_label.value,
                "notes": feedback.notes,
                "ts": datetime.utcnow().isoformat(),
            }
        )
        state.ai_context["feedback_history"] = history[-50:]  # cap history
        state.updated_at = datetime.utcnow()

        self.db.commit()
        self.db.refresh(state)
        return state