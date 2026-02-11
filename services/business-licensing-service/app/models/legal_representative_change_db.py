# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/models/legal_representative_change_db.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): sqlalchemy, sqlalchemy.dialects.postgresql, app.core.db.database
# Imports (VI): sqlalchemy, sqlalchemy.dialects.postgresql, app.core.db.database
# Functions (EN): none
# Functions (VI): none
# Classes (EN): LegalRepresentativeChange
# Classes (VI): LegalRepresentativeChange
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File: services/business-licensing-service/app/models/legal_representative_change_db.py
# PHASE 4 – ORM MODEL (STRUCTURE ONLY)
# DATABASE STRUCTURE ONLY – NO BUSINESS LOGIC – NO SIDE EFFECTS

"""
Legal Representative Change Procedure ORM model (structure only)
Mô hình ORM cho thủ tục thay đổi người đại diện pháp luật (chỉ cấu trúc)

Defines database table structure for legal representative change requests.
Định nghĩa cấu trúc bảng cơ sở dữ liệu cho hồ sơ thay đổi người đại diện pháp luật.

No business logic, validation, relationships, or side effects included.
Không chứa logic nghiệp vụ, kiểm tra, quan hệ hay tác dụng phụ.
"""

from sqlalchemy import Column, DateTime, JSON, String
from sqlalchemy.dialects.postgresql import UUID

from app.core.db.database import Base


class LegalRepresentativeChange(Base):
	__tablename__ = "legal_representative_change"

	id = Column(UUID(as_uuid=True), primary_key=True)
	request_id = Column(UUID(as_uuid=True), unique=True, index=True, nullable=False)
	procedure_code = Column(String, index=True, nullable=False)
	status = Column(String, nullable=False)
	payload = Column(JSON, nullable=True)
	created_at = Column(DateTime, nullable=False)
	updated_at = Column(DateTime, nullable=False)
