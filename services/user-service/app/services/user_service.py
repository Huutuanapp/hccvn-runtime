# ============================================
# File: hccvn-runtime/services/user-service/app/services/user_service.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): uuid, datetime, typing, sqlalchemy.orm, sqlalchemy.exc, app.models.user_profile, app.models.user_behavior, app.models.ai_learning_state, app.schemas.user, app.services.audit_trail
# Imports (VI): uuid, datetime, typing, sqlalchemy.orm, sqlalchemy.exc, app.models.user_profile, app.models.user_behavior, app.models.ai_learning_state, app.schemas.user, app.services.audit_trail
# Functions (EN): none
# Functions (VI): none
# Classes (EN): UserService
# Classes (VI): UserService
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# =========================================================
# File Path: services/user-service/app/services/user_service.py
# =========================================================
"""
User Service – Business Logic Only (C2 FINAL – LOCKED)

EN:
- Core business logic for user domain.
- AUTH-AGNOSTIC: does NOT know JWT, request, gateway, headers.
- Receives ONLY validated business inputs (UUID, DTOs, primitives).
- All side-effects (audit) are append-only and explicit.

VI:
- Lớp nghiệp vụ trung tâm cho domain user.
- KHÔNG BIẾT JWT / request / gateway.
- Chỉ nhận dữ liệu nghiệp vụ đã được xác thực bên ngoài.
- Mọi side-effect (audit) là ghi bất biến (append-only).
"""

from uuid import UUID
from datetime import datetime
from typing import Optional, Dict, Any

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.models.user_profile import UserProfile
from app.models.user_behavior import UserBehavior
from app.models.ai_learning_state import AILearningState
from app.schemas.user import UserProfileUpdate
from app.services.audit_trail import log_user_action


class UserService:
    """
    EN:
    Service layer for user domain business logic.

    VI:
    Lớp service xử lý nghiệp vụ cho domain user.
    """

    def __init__(self, db: Session):
        """
        EN: Inject database session.
        VI: Tiêm session database.
        """
        self.db = db

    # =====================================================
    # USER PROFILE
    # =====================================================

    def get_or_create_profile(self, user_id: UUID) -> UserProfile:
        """
        EN:
        Get user profile or create default profile if missing.

        VI:
        Lấy hồ sơ người dùng hoặc tạo hồ sơ mặc định nếu chưa tồn tại.
        """
        try:
            profile = (
                self.db.query(UserProfile)
                .filter(UserProfile.user_id == user_id)
                .first()
            )

            if profile:
                return profile

            profile = UserProfile(
                user_id=user_id,
                department=None,
                role="RECEIVER",
                position=None,
                consent_ai_learning=False,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )

            self.db.add(profile)
            self.db.commit()
            self.db.refresh(profile)

            # EN: Append audit record (profile created)
            # VI: Ghi audit bất biến (tạo hồ sơ)
            log_user_action(
                db=self.db,
                user_id=user_id,
                action_type="profile_created",
                source="system",
            )

            return profile

        except IntegrityError:
            # EN: Handle race condition (created concurrently)
            # VI: Xử lý trường hợp tạo đồng thời
            self.db.rollback()
            return (
                self.db.query(UserProfile)
                .filter(UserProfile.user_id == user_id)
                .first()
            )
        except SQLAlchemyError:
            self.db.rollback()
            raise

    def update_profile(
        self,
        user_id: UUID,
        update_data: UserProfileUpdate,
    ) -> UserProfile:
        """
        EN:
        Update user profile with provided fields only.

        VI:
        Cập nhật hồ sơ người dùng theo các trường được gửi lên.
        """
        try:
            profile = (
                self.db.query(UserProfile)
                .filter(UserProfile.user_id == user_id)
                .first()
            )

            if not profile:
                raise ValueError(f"Profile not found for user {user_id}")

            # EN: Patch-style update (only provided fields)
            # VI: Cập nhật kiểu patch (chỉ field được truyền)
            updated_fields = []
            for field, value in update_data.model_dump(
                exclude_unset=True
            ).items():
                setattr(profile, field, value)
                updated_fields.append(field)

            profile.updated_at = datetime.utcnow()

            self.db.commit()
            self.db.refresh(profile)

            # EN: Append audit record (profile updated)
            # VI: Ghi audit bất biến (cập nhật hồ sơ)
            log_user_action(
                db=self.db,
                user_id=user_id,
                action_type="profile_updated",
                source="api",
                metadata={"fields": updated_fields},
            )

            return profile

        except SQLAlchemyError:
            self.db.rollback()
            raise

    # =====================================================
    # AI LEARNING STATE
    # =====================================================

    def get_or_create_ai_learning_state(
        self,
        user_id: UUID,
    ) -> AILearningState:
        """
        EN:
        Get or initialize AI learning state for user.

        VI:
        Lấy hoặc khởi tạo trạng thái học AI cho người dùng.
        """
        try:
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
                model_version="1.0",
                ai_context={},
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )

            self.db.add(state)
            self.db.commit()
            self.db.refresh(state)

            return state

        except IntegrityError:
            self.db.rollback()
            return (
                self.db.query(AILearningState)
                .filter(AILearningState.user_id == user_id)
                .first()
            )
        except SQLAlchemyError:
            self.db.rollback()
            raise

    def update_ai_learning_state(
        self,
        *,
        user_id: UUID,
        rating: int,
        comment: Optional[str],
        ai_result_id: Optional[str],
        update_context: Optional[Dict[str, Any]] = None,
    ) -> AILearningState:
        """
        EN:
        Update AI learning state using normalized business inputs.
        Deterministic, rules-first, auditable.

        VI:
        Cập nhật trạng thái học AI bằng dữ liệu nghiệp vụ đã chuẩn hóa.
        Tính toán xác định, dễ kiểm toán.
        """
        try:
            state = (
                self.db.query(AILearningState)
                .filter(AILearningState.user_id == user_id)
                .first()
            )

            if not state:
                raise ValueError(
                    f"AI learning state not found for user {user_id}"
                )

            # EN: Weighted confidence update (deterministic)
            # VI: Cập nhật confidence theo trọng số (xác định)
            rating_weight = rating / 5.0
            state.confidence_score = (
                state.confidence_score * 0.7 + rating_weight * 0.3
            )

            state.last_feedback = datetime.utcnow()

            # EN: Append feedback history (inside ai_context)
            # VI: Ghi lịch sử phản hồi trong ai_context
            if "feedback_history" not in state.ai_context:
                state.ai_context["feedback_history"] = []

            state.ai_context["feedback_history"].append(
                {
                    "rating": rating,
                    "comment": comment,
                    "ai_result_id": ai_result_id,
                    "timestamp": datetime.utcnow().isoformat(),
                }
            )

            # EN: Optional context enrichment
            # VI: Bổ sung context nếu có
            if update_context:
                state.ai_context.update(update_context)

            state.updated_at = datetime.utcnow()

            self.db.commit()
            self.db.refresh(state)

            # EN: Append audit record (AI feedback processed)
            # VI: Ghi audit bất biến (xử lý phản hồi AI)
            log_user_action(
                db=self.db,
                user_id=user_id,
                action_type="ai_feedback_processed",
                source="system",
                metadata={
                    "rating": rating,
                    "ai_result_id": ai_result_id,
                },
            )

            return state

        except SQLAlchemyError:
            self.db.rollback()
            raise