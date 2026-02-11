# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/repositories/dissolution_repository.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): sqlalchemy.orm, uuid, typing, app.models.dissolution_db
# Imports (VI): sqlalchemy.orm, uuid, typing, app.models.dissolution_db
# Functions (EN): none
# Functions (VI): none
# Classes (EN): DissolutionRepository
# Classes (VI): DissolutionRepository
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File: services/business-licensing-service/app/services/repositories/dissolution_repository.py
# PHASE 5 – REPOSITORY (DATA ACCESS ONLY)
# DATA ACCESS ONLY – NO BUSINESS LOGIC – NO SIDE EFFECTS

"""
Dissolution Repository
Kho lưu trữ giải thể doanh nghiệp

Data access abstraction layer for Dissolution ORM model.
Lớp trừu tượng truy cập dữ liệu cho mô hình ORM giải thể doanh nghiệp.

Provides CRUD and query operations only. No business logic.
Cung cấp các hoạt động CRUD và truy vấn. Không có logic nghiệp vụ.
"""

from sqlalchemy.orm import Session
from uuid import UUID
from typing import List, Optional
from app.models.dissolution_db import Dissolution


class DissolutionRepository:
    """Data access layer for Dissolution model."""

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, id: UUID) -> Optional[Dissolution]:
        """Retrieve dissolution record by primary key."""
        return self.db.query(Dissolution).filter(Dissolution.id == id).first()

    def get_by_request_id(self, request_id: UUID) -> Optional[Dissolution]:
        """Retrieve dissolution record by request ID."""
        return self.db.query(Dissolution).filter(Dissolution.request_id == request_id).first()

    def list_by_procedure_code(self, procedure_code: str) -> List[Dissolution]:
        """List all dissolution records matching procedure code."""
        return self.db.query(Dissolution).filter(
            Dissolution.procedure_code == procedure_code
        ).all()

    def create(self, dissolution: Dissolution) -> Dissolution:
        """Create new dissolution record."""
        self.db.add(dissolution)
        self.db.commit()
        self.db.refresh(dissolution)
        return dissolution

    def update(self, id: UUID, data: dict) -> Optional[Dissolution]:
        """Update dissolution record."""
        record = self.get_by_id(id)
        if record:
            for key, value in data.items():
                setattr(record, key, value)
            self.db.commit()
            self.db.refresh(record)
        return record

    def delete(self, id: UUID) -> bool:
        """Delete dissolution record."""
        record = self.get_by_id(id)
        if record:
            self.db.delete(record)
            self.db.commit()
            return True
        return False
