# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/repositories/resumption_repository.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): sqlalchemy.orm, uuid, typing, app.models.resumption_db
# Imports (VI): sqlalchemy.orm, uuid, typing, app.models.resumption_db
# Functions (EN): none
# Functions (VI): none
# Classes (EN): ResumptionRepository
# Classes (VI): ResumptionRepository
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File: services/business-licensing-service/app/services/repositories/resumption_repository.py
# PHASE 5 – REPOSITORY (DATA ACCESS ONLY)
# DATA ACCESS ONLY – NO BUSINESS LOGIC – NO SIDE EFFECTS

"""
Resumption Repository
Kho lưu trữ hoạt động trở lại

Data access abstraction layer for Resumption ORM model.
Lớp trừu tượng truy cập dữ liệu cho mô hình ORM hoạt động trở lại.

Provides CRUD and query operations only. No business logic.
Cung cấp các hoạt động CRUD và truy vấn. Không có logic nghiệp vụ.
"""

from sqlalchemy.orm import Session
from uuid import UUID
from typing import List, Optional
from app.models.resumption_db import Resumption


class ResumptionRepository:
    """Data access layer for Resumption model."""

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, id: UUID) -> Optional[Resumption]:
        """Retrieve resumption record by primary key."""
        return self.db.query(Resumption).filter(Resumption.id == id).first()

    def get_by_request_id(self, request_id: UUID) -> Optional[Resumption]:
        """Retrieve resumption record by request ID."""
        return self.db.query(Resumption).filter(Resumption.request_id == request_id).first()

    def list_by_procedure_code(self, procedure_code: str) -> List[Resumption]:
        """List all resumption records matching procedure code."""
        return self.db.query(Resumption).filter(
            Resumption.procedure_code == procedure_code
        ).all()

    def create(self, resumption: Resumption) -> Resumption:
        """Create new resumption record."""
        self.db.add(resumption)
        self.db.commit()
        self.db.refresh(resumption)
        return resumption

    def update(self, id: UUID, data: dict) -> Optional[Resumption]:
        """Update resumption record."""
        record = self.get_by_id(id)
        if record:
            for key, value in data.items():
                setattr(record, key, value)
            self.db.commit()
            self.db.refresh(record)
        return record

    def delete(self, id: UUID) -> bool:
        """Delete resumption record."""
        record = self.get_by_id(id)
        if record:
            self.db.delete(record)
            self.db.commit()
            return True
        return False
