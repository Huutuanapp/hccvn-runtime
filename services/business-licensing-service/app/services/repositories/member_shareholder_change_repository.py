# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/repositories/member_shareholder_change_repository.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): sqlalchemy.orm, uuid, typing, app.models.member_shareholder_change_db
# Imports (VI): sqlalchemy.orm, uuid, typing, app.models.member_shareholder_change_db
# Functions (EN): none
# Functions (VI): none
# Classes (EN): MemberShareholderChangeRepository
# Classes (VI): MemberShareholderChangeRepository
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File: services/business-licensing-service/app/services/repositories/member_shareholder_change_repository.py
# PHASE 5 – REPOSITORY (DATA ACCESS ONLY)
# DATA ACCESS ONLY – NO BUSINESS LOGIC – NO SIDE EFFECTS

"""
Member/Shareholder Change Repository
Kho lưu trữ thay đổi thành viên/cổ đông

Data access abstraction layer for Member/Shareholder Change ORM model.
Lớp trừu tượng truy cập dữ liệu cho mô hình ORM thay đổi thành viên/cổ đông.

Provides CRUD and query operations only. No business logic.
Cung cấp các hoạt động CRUD và truy vấn. Không có logic nghiệp vụ.
"""

from sqlalchemy.orm import Session
from uuid import UUID
from typing import List, Optional
from app.models.member_shareholder_change_db import MemberShareholderChange


class MemberShareholderChangeRepository:
    """Data access layer for MemberShareholderChange model."""

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, id: UUID) -> Optional[MemberShareholderChange]:
        """Retrieve member/shareholder change record by primary key."""
        return self.db.query(MemberShareholderChange).filter(
            MemberShareholderChange.id == id
        ).first()

    def get_by_request_id(self, request_id: UUID) -> Optional[MemberShareholderChange]:
        """Retrieve member/shareholder change record by request ID."""
        return self.db.query(MemberShareholderChange).filter(
            MemberShareholderChange.request_id == request_id
        ).first()

    def list_by_procedure_code(self, procedure_code: str) -> List[MemberShareholderChange]:
        """List all member/shareholder change records matching procedure code."""
        return self.db.query(MemberShareholderChange).filter(
            MemberShareholderChange.procedure_code == procedure_code
        ).all()

    def create(self, member_shareholder_change: MemberShareholderChange) -> MemberShareholderChange:
        """Create new member/shareholder change record."""
        self.db.add(member_shareholder_change)
        self.db.commit()
        self.db.refresh(member_shareholder_change)
        return member_shareholder_change

    def update(self, id: UUID, data: dict) -> Optional[MemberShareholderChange]:
        """Update member/shareholder change record."""
        record = self.get_by_id(id)
        if record:
            for key, value in data.items():
                setattr(record, key, value)
            self.db.commit()
            self.db.refresh(record)
        return record

    def delete(self, id: UUID) -> bool:
        """Delete member/shareholder change record."""
        record = self.get_by_id(id)
        if record:
            self.db.delete(record)
            self.db.commit()
            return True
        return False
