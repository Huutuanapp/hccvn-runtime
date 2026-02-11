# ============================================
# File: hccvn-runtime/services/auth-service/app/models/case_document.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): datetime, sqlalchemy, sqlalchemy.dialects.postgresql, sqlalchemy.orm, app.models.user
# Imports (VI): datetime, sqlalchemy, sqlalchemy.dialects.postgresql, sqlalchemy.orm, app.models.user
# Functions (EN): none
# Functions (VI): none
# Classes (EN): Case, Document
# Classes (VI): Case, Document
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
Case and Document models (core domain snapshot for orchestration)
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, Text, Index
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from app.models.user import Base

class Case(Base):
    __tablename__ = "cases"

    id = Column(Integer, primary_key=True, autoincrement=True)
    external_id = Column(String(100), nullable=True, unique=True, index=True)
    title = Column(String(255), nullable=False)
    status = Column(String(50), nullable=False, default="draft", index=True)
    type = Column(String(100), nullable=False, default="business_licensing", index=True)
    submitter_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    assigned_to = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    case_metadata = Column(JSONB, nullable=True)  # Renamed from 'metadata' to avoid SQLAlchemy reserved name
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)

    documents = relationship("Document", back_populates="case", cascade="all, delete-orphan")


class Document(Base):
    __tablename__ = "documents"
    __table_args__ = (
        Index("ix_documents_case_status", "case_id", "status"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    case_id = Column(Integer, ForeignKey("cases.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    type = Column(String(100), nullable=False)
    size = Column(Integer, nullable=True)
    storage_uri = Column(String(500), nullable=True)
    status = Column(String(50), nullable=False, default="uploaded", index=True)
    ai_summary = Column(Text, nullable=True)
    ai_metadata = Column(JSONB, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)

    case = relationship("Case", back_populates="documents")