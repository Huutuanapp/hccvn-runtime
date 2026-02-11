# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/repositories/capital_change_repository.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): sqlalchemy.orm, uuid, typing, app.models.capital_change_db
# Imports (VI): sqlalchemy.orm, uuid, typing, app.models.capital_change_db
# Functions (EN): none
# Functions (VI): none
# Classes (EN): CapitalChangeRepository
# Classes (VI): CapitalChangeRepository
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File: services/business-licensing-service/app/services/repositories/capital_change_repository.py
# PHASE 5 – REPOSITORY (DATA ACCESS ONLY)
# DATA ACCESS ONLY – NO BUSINESS LOGIC – NO SIDE EFFECTS

"""
Capital Change Repository
Kho lưu trữ thay đổi vốn

Data access abstraction layer for Capital Change ORM model.
Lớp trừu tượng truy cập dữ liệu cho mô hình ORM thay đổi vốn.

Provides CRUD and query operations only. No business logic.
Cung cấp các hoạt động CRUD và truy vấn. Không có logic nghiệp vụ.
"""

from sqlalchemy.orm import Session
from uuid import UUID
from typing import List, Optional
from app.models.capital_change_db import CapitalChange


class CapitalChangeRepository:
    """Data access layer for CapitalChange model."""

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, id: UUID) -> Optional[CapitalChange]:
        """Retrieve capital change record by primary key."""
        return self.db.query(CapitalChange).filter(CapitalChange.id == id).first()

    def get_by_request_id(self, request_id: UUID) -> Optional[CapitalChange]:
        """Retrieve capital change record by request ID."""
        return self.db.query(CapitalChange).filter(CapitalChange.request_id == request_id).first()

    def list_by_procedure_code(self, procedure_code: str) -> List[CapitalChange]:
        """List all capital change records matching procedure code."""
        return self.db.query(CapitalChange).filter(
            CapitalChange.procedure_code == procedure_code
        ).all()

    def create(self, capital_change: CapitalChange) -> CapitalChange:
        """Create new capital change record."""
        self.db.add(capital_change)
        self.db.commit()
        self.db.refresh(capital_change)
        return capital_change

    def update(self, id: UUID, data: dict) -> Optional[CapitalChange]:
        """Update capital change record."""
        record = self.get_by_id(id)
        if record:
            for key, value in data.items():
                setattr(record, key, value)
            self.db.commit()
            self.db.refresh(record)
        return record

    def delete(self, id: UUID) -> bool:
        """Delete capital change record."""
        record = self.get_by_id(id)
        if record:
            self.db.delete(record)
            self.db.commit()
            return True
        return False
