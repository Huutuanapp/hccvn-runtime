# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/repositories/legal_representative_change_repository.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): sqlalchemy.orm, uuid, typing, app.models.legal_representative_change_db
# Imports (VI): sqlalchemy.orm, uuid, typing, app.models.legal_representative_change_db
# Functions (EN): none
# Functions (VI): none
# Classes (EN): LegalRepresentativeChangeRepository
# Classes (VI): LegalRepresentativeChangeRepository
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File: services/business-licensing-service/app/services/repositories/legal_representative_change_repository.py
# PHASE 5 – REPOSITORY (DATA ACCESS ONLY)
# DATA ACCESS ONLY – NO BUSINESS LOGIC – NO SIDE EFFECTS

"""
Legal Representative Change Repository
Kho lưu trữ thay đổi người đại diện pháp luật

Data access abstraction layer for Legal Representative Change ORM model.
Lớp trừu tượng truy cập dữ liệu cho mô hình ORM thay đổi người đại diện pháp luật.

Provides CRUD and query operations only. No business logic.
Cung cấp các hoạt động CRUD và truy vấn. Không có logic nghiệp vụ.
"""

from sqlalchemy.orm import Session
from uuid import UUID
from typing import List, Optional
from app.models.legal_representative_change_db import LegalRepresentativeChange


class LegalRepresentativeChangeRepository:
    """Data access layer for LegalRepresentativeChange model."""

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, id: UUID) -> Optional[LegalRepresentativeChange]:
        """Retrieve legal representative change record by primary key."""
        return self.db.query(LegalRepresentativeChange).filter(
            LegalRepresentativeChange.id == id
        ).first()

    def get_by_request_id(self, request_id: UUID) -> Optional[LegalRepresentativeChange]:
        """Retrieve legal representative change record by request ID."""
        return self.db.query(LegalRepresentativeChange).filter(
            LegalRepresentativeChange.request_id == request_id
        ).first()

    def list_by_procedure_code(self, procedure_code: str) -> List[LegalRepresentativeChange]:
        """List all legal representative change records matching procedure code."""
        return self.db.query(LegalRepresentativeChange).filter(
            LegalRepresentativeChange.procedure_code == procedure_code
        ).all()

    def create(self, legal_representative_change: LegalRepresentativeChange) -> LegalRepresentativeChange:
        """Create new legal representative change record."""
        self.db.add(legal_representative_change)
        self.db.commit()
        self.db.refresh(legal_representative_change)
        return legal_representative_change

    def update(self, id: UUID, data: dict) -> Optional[LegalRepresentativeChange]:
        """Update legal representative change record."""
        record = self.get_by_id(id)
        if record:
            for key, value in data.items():
                setattr(record, key, value)
            self.db.commit()
            self.db.refresh(record)
        return record

    def delete(self, id: UUID) -> bool:
        """Delete legal representative change record."""
        record = self.get_by_id(id)
        if record:
            self.db.delete(record)
            self.db.commit()
            return True
        return False
