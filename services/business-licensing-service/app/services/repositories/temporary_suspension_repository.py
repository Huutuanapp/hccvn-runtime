# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/repositories/temporary_suspension_repository.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): sqlalchemy.orm, uuid, typing, app.models.temporary_suspension_db
# Imports (VI): sqlalchemy.orm, uuid, typing, app.models.temporary_suspension_db
# Functions (EN): none
# Functions (VI): none
# Classes (EN): TemporarySuspensionRepository
# Classes (VI): TemporarySuspensionRepository
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File: services/business-licensing-service/app/services/repositories/temporary_suspension_repository.py
# PHASE 5 – REPOSITORY (DATA ACCESS ONLY)
# DATA ACCESS ONLY – NO BUSINESS LOGIC – NO SIDE EFFECTS

"""
Temporary Suspension Repository
Kho lưu trữ tạm ngừng kinh doanh

Data access abstraction layer for Temporary Suspension ORM model.
Lớp trừu tượng truy cập dữ liệu cho mô hình ORM tạm ngừng kinh doanh.

Provides CRUD and query operations only. No business logic.
Cung cấp các hoạt động CRUD và truy vấn. Không có logic nghiệp vụ.
"""

from sqlalchemy.orm import Session
from uuid import UUID
from typing import List, Optional
from app.models.temporary_suspension_db import TemporarySuspension


class TemporarySuspensionRepository:
    """Data access layer for TemporarySuspension model."""

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, id: UUID) -> Optional[TemporarySuspension]:
        """Retrieve temporary suspension record by primary key."""
        return self.db.query(TemporarySuspension).filter(TemporarySuspension.id == id).first()

    def get_by_request_id(self, request_id: UUID) -> Optional[TemporarySuspension]:
        """Retrieve temporary suspension record by request ID."""
        return self.db.query(TemporarySuspension).filter(
            TemporarySuspension.request_id == request_id
        ).first()

    def list_by_procedure_code(self, procedure_code: str) -> List[TemporarySuspension]:
        """List all temporary suspension records matching procedure code."""
        return self.db.query(TemporarySuspension).filter(
            TemporarySuspension.procedure_code == procedure_code
        ).all()

    def create(self, temporary_suspension: TemporarySuspension) -> TemporarySuspension:
        """Create new temporary suspension record."""
        self.db.add(temporary_suspension)
        self.db.commit()
        self.db.refresh(temporary_suspension)
        return temporary_suspension

    def update(self, id: UUID, data: dict) -> Optional[TemporarySuspension]:
        """Update temporary suspension record."""
        record = self.get_by_id(id)
        if record:
            for key, value in data.items():
                setattr(record, key, value)
            self.db.commit()
            self.db.refresh(record)
        return record

    def delete(self, id: UUID) -> bool:
        """Delete temporary suspension record."""
        record = self.get_by_id(id)
        if record:
            self.db.delete(record)
            self.db.commit()
            return True
        return False
