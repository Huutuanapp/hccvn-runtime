# ============================================
# File: hccvn-runtime/services/data-ingestion-service/app/models/models.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): uuid, sqlalchemy, sqlalchemy.dialects.postgresql, db
# Imports (VI): uuid, sqlalchemy, sqlalchemy.dialects.postgresql, db
# Functions (EN): none
# Functions (VI): none
# Classes (EN): IngestedFile
# Classes (VI): IngestedFile
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
import uuid
from sqlalchemy import Column, String, DateTime, text, UniqueConstraint, Text, JSON
from sqlalchemy.dialects.postgresql import UUID
from app.core.db import Base


class IngestedFile(Base):
    __tablename__ = "ingested_files"
    __table_args__ = (UniqueConstraint("source_type", "checksum", name="uq_ingest_source_checksum"),)

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_type = Column(String(50), nullable=False)
    source_ref = Column(String(255), nullable=True)
    owner_identifier = Column(String(255), nullable=True)
    filename = Column(String(255), nullable=False)
    checksum = Column(String(128), nullable=False)
    mime_type = Column(String(100), nullable=False)
    storage_path = Column(String(512), nullable=False)
    status = Column(String(50), nullable=False, default="received")
    created_at = Column(DateTime(timezone=True), server_default=text("CURRENT_TIMESTAMP"))
    extracted_text = Column(Text, nullable=True)
    ai_result = Column(JSON, nullable=True)
    ai_version = Column(String(50), nullable=True)
