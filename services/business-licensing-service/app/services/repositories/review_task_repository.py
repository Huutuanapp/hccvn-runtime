# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/repositories/review_task_repository.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, uuid, sqlalchemy.orm, sqlalchemy, app.models.review_task_db
# Imports (VI): typing, uuid, sqlalchemy.orm, sqlalchemy, app.models.review_task_db
# Functions (EN): none
# Functions (VI): none
# Classes (EN): ReviewTaskRepository
# Classes (VI): ReviewTaskRepository
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File: services/business-licensing-service/app/services/repositories/review_task_repository.py
# PHASE 6 – REPOSITORY (DATA ACCESS ONLY)
# DATA ACCESS ONLY – NO BUSINESS LOGIC – NO SIDE EFFECTS

"""
Review Task Repository
Kho lưu trữ nhiệm vụ rà soát

Data access abstraction layer for ReviewTask ORM model.
Lớp trừu tượng truy cập dữ liệu cho mô hình ReviewTask.

Provides CRUD and queue queries only. No business logic.
Cung cấp CRUD và truy vấn hàng đợi. Không có logic nghiệp vụ.
"""

from typing import List, Optional
from uuid import UUID

from sqlalchemy.orm import Session
from sqlalchemy import asc

from app.models.review_task_db import ReviewTask


class ReviewTaskRepository:
    """Data access layer for ReviewTask model."""

    def __init__(self, db: Session):
        self.db = db

    def create(self, task: ReviewTask) -> ReviewTask:
        """Create new review task record."""
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)
        return task

    def get_by_id(self, task_id: UUID) -> Optional[ReviewTask]:
        """Retrieve review task by primary key."""
        return self.db.query(ReviewTask).filter(ReviewTask.id == task_id).first()

    def find_active_by_procedure(self, procedure_id: UUID) -> Optional[ReviewTask]:
        """Find most recent active task for a procedure (not completed)."""
        return (
            self.db.query(ReviewTask)
            .filter(
                ReviewTask.procedure_id == procedure_id,
                ReviewTask.status.in_(["PENDING", "IN_REVIEW"]),
            )
            .order_by(ReviewTask.created_at.desc())
            .first()
        )

    def list_queue(self) -> List[ReviewTask]:
        """List active queue ordered by SLA due time."""
        return (
            self.db.query(ReviewTask)
            .filter(ReviewTask.status.in_(["PENDING", "IN_REVIEW"]))
            .order_by(asc(ReviewTask.sla_due_at))
            .all()
        )

    def update(self, task_id: UUID, data: dict) -> Optional[ReviewTask]:
        """Update review task fields."""
        task = self.get_by_id(task_id)
        if not task:
            return None
        for key, value in data.items():
            setattr(task, key, value)
        self.db.commit()
        self.db.refresh(task)
        return task
