# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/review_service.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): dataclasses, datetime, enum, typing, uuid, sqlalchemy.orm, app.core.audit_logger, app.core.permissions.matrix, app.models.review_task_db, app.services.repositories.review_task_repository, app.services.state_machine_service
# Imports (VI): dataclasses, datetime, enum, typing, uuid, sqlalchemy.orm, app.core.audit_logger, app.core.permissions.matrix, app.models.review_task_db, app.services.repositories.review_task_repository, app.services.state_machine_service
# Functions (EN): none
# Functions (VI): none
# Classes (EN): ReviewTaskStatus, ReviewDecisionAction, ReviewTaskDTO, ReviewServiceError, ReviewService
# Classes (VI): ReviewTaskStatus, ReviewDecisionAction, ReviewTaskDTO, ReviewServiceError, ReviewService
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File: services/business-licensing-service/app/services/review_service.py
# PHASE 6 – HITL REVIEW SERVICE (BUSINESS RULES)
# BUSINESS LOGIC ONLY – ORCHESTRATION AND GOVERNANCE

"""
Review Service
Dịch vụ rà soát

Coordinates human-in-the-loop review tasks with SLA and audit logging.
Điều phối nhiệm vụ rà soát có con người với SLA và ghi âm kiểm toán.

ADDITIVE ONLY: Does not modify UC detection, confidence, or Phase 5 audit flows.
CHỈ BỔ SUNG: Không sửa đổi phát hiện UC, độ tin cậy, hoặc luồng kiểm toán P5.
"""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from enum import Enum
from typing import List, Optional
from uuid import UUID, uuid4

from sqlalchemy.orm import Session

from app.core.audit_logger import audit_logger
from app.core.permissions.matrix import Role, Action, ROLE_ACTOR_MAP
from app.models.review_task_db import ReviewTask
from app.services.repositories.review_task_repository import ReviewTaskRepository
from app.services.state_machine_service import ActorType


class ReviewTaskStatus(str, Enum):
    """Review task lifecycle states."""
    PENDING = "PENDING"
    IN_REVIEW = "IN_REVIEW"
    COMPLETED = "COMPLETED"


class ReviewDecisionAction(str, Enum):
    """Final human decision actions."""
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


@dataclass
class ReviewTaskDTO:
    """Lightweight DTO for queue responses."""
    id: UUID
    procedure_id: UUID
    procedure_code: str
    status: ReviewTaskStatus
    sla_due_at: datetime
    created_at: datetime
    updated_at: datetime
    decision_action: Optional[str]
    decision_reason: Optional[str]
    decided_by_role: Optional[str]


class ReviewServiceError(Exception):
    """Domain error for review operations."""

    def __init__(self, message: str, code: str):
        self.message = message
        self.code = code
        super().__init__(message)


class ReviewService:
    """Service orchestrating HITL review tasks with SLA and audit logging."""

    def __init__(self, db: Session, sla_minutes: int = 30):
        self.db = db
        self.sla_minutes = max(sla_minutes, 1)  # ensure positive SLA
        self.repository = ReviewTaskRepository(db)

    def create_review_task(self, procedure_id: UUID, procedure_code: str, role: Role) -> ReviewTask:
        """
        Create or reuse an active review task for a procedure.
        Tạo hoặc tái sử dụng nhiệm vụ rà soát đang hoạt động cho một thủ tục.
        """
        # Idempotent: return existing active task if present
        existing = self.repository.find_active_by_procedure(procedure_id)
        if existing:
            return existing

        now = datetime.now(timezone.utc)
        task = ReviewTask(
            id=uuid4(),
            procedure_id=procedure_id,
            procedure_code=procedure_code,
            status=ReviewTaskStatus.PENDING.value,
            sla_due_at=now + timedelta(minutes=self.sla_minutes),
            created_at=now,
            updated_at=now,
            decision_action=None,
            decision_reason=None,
            decided_by_role=None,
            decided_by_actor=None,
            decision_made_at=None,
        )

        created = self.repository.create(task)

        # Append-only audit for task creation
        audit_logger.log_review_task_created(
            role=role,
            procedure_id=procedure_id,
            procedure_code=procedure_code,
            sla_due_at=created.sla_due_at,
        )

        return created

    def list_queue(self) -> List[ReviewTaskDTO]:
        """
        Return active queue ordered by SLA.
        Trả về hàng đợi đang hoạt động được sắp theo SLA.
        """
        tasks = self.repository.list_queue()
        return [
            ReviewTaskDTO(
                id=task.id,
                procedure_id=task.procedure_id,
                procedure_code=task.procedure_code,
                status=ReviewTaskStatus(task.status),
                sla_due_at=task.sla_due_at,
                created_at=task.created_at,
                updated_at=task.updated_at,
                decision_action=task.decision_action,
                decision_reason=task.decision_reason,
                decided_by_role=task.decided_by_role,
            )
            for task in tasks
        ]

    def record_decision(
        self,
        task_id: UUID,
        decision: ReviewDecisionAction,
        reason: str,
        role: Role,
    ) -> ReviewTask:
        """
        Record final human decision with mandatory reason.
        Ghi nhận quyết định cuối cùng của con người với lý do bắt buộc.
        """
        if not reason or not reason.strip():
            raise ReviewServiceError("Decision reason is required", code="REASON_REQUIRED")

        actor = ROLE_ACTOR_MAP.get(role, ActorType.HUMAN)
        if actor != ActorType.HUMAN:
            raise ReviewServiceError("Final decision requires human actor", code="HUMAN_REQUIRED")

        task = self.repository.get_by_id(task_id)
        if not task:
            raise ReviewServiceError("Review task not found", code="TASK_NOT_FOUND")

        if task.status == ReviewTaskStatus.COMPLETED.value:
            raise ReviewServiceError("Review task already completed", code="TASK_COMPLETED")

        now = datetime.now(timezone.utc)
        updated = self.repository.update(
            task_id,
            {
                "status": ReviewTaskStatus.COMPLETED.value,
                "decision_action": decision.value,
                "decision_reason": reason.strip(),
                "decided_by_role": role.value,
                "decided_by_actor": actor.value,
                "decision_made_at": now,
                "updated_at": now,
            },
        )
        if not updated:
            raise ReviewServiceError("Failed to update review task", code="UPDATE_FAILED")

        # Append-only audit for human decision
        audit_logger.log_review_decision(
            role=role,
            procedure_id=updated.procedure_id,
            procedure_code=updated.procedure_code,
            decision=decision.value,
            reason=reason.strip(),
        )

        return updated
