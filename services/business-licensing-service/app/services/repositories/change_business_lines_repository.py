# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/repositories/change_business_lines_repository.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): sqlalchemy.orm, uuid, typing, app.models.change_business_lines_db
# Imports (VI): sqlalchemy.orm, uuid, typing, app.models.change_business_lines_db
# Functions (EN): none
# Functions (VI): none
# Classes (EN): ChangeBusinessLinesRepository
# Classes (VI): ChangeBusinessLinesRepository
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File: services/business-licensing-service/app/services/repositories/change_business_lines_repository.py
# PHASE 5 – REPOSITORY (DATA ACCESS ONLY)
# DATA ACCESS ONLY – NO BUSINESS LOGIC – NO SIDE EFFECTS

"""
Change Business Lines Repository
Kho lưu trữ thay đổi ngành nghề kinh doanh

Data access abstraction layer for Change Business Lines ORM model.
Lớp trừu tượng truy cập dữ liệu cho mô hình ORM thay đổi ngành nghề kinh doanh.

Provides CRUD and query operations only. No business logic.
Cung cấp các hoạt động CRUD và truy vấn. Không có logic nghiệp vụ.
"""

from sqlalchemy.orm import Session
from uuid import UUID
from typing import List, Optional
from app.models.change_business_lines_db import ChangeBusinessLines


class ChangeBusinessLinesRepository:
    """Data access layer for ChangeBusinessLines model."""

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, id: UUID) -> Optional[ChangeBusinessLines]:
        """Retrieve change business lines record by primary key."""
        return self.db.query(ChangeBusinessLines).filter(ChangeBusinessLines.id == id).first()

    def get_by_request_id(self, request_id: UUID) -> Optional[ChangeBusinessLines]:
        """Retrieve change business lines record by request ID."""
        return self.db.query(ChangeBusinessLines).filter(
            ChangeBusinessLines.request_id == request_id
        ).first()

    def list_by_procedure_code(self, procedure_code: str) -> List[ChangeBusinessLines]:
        """List all change business lines records matching procedure code."""
        return self.db.query(ChangeBusinessLines).filter(
            ChangeBusinessLines.procedure_code == procedure_code
        ).all()

    def create(self, change_business_lines: ChangeBusinessLines) -> ChangeBusinessLines:
        """Create new change business lines record."""
        self.db.add(change_business_lines)
        self.db.commit()
        self.db.refresh(change_business_lines)
        return change_business_lines

    def update(self, id: UUID, data: dict) -> Optional[ChangeBusinessLines]:
        """Update change business lines record."""
        record = self.get_by_id(id)
        if record:
            for key, value in data.items():
                setattr(record, key, value)
            self.db.commit()
            self.db.refresh(record)
        return record

    def delete(self, id: UUID) -> bool:
        """Delete change business lines record."""
        record = self.get_by_id(id)
        if record:
            self.db.delete(record)
            self.db.commit()
            return True
        return False
