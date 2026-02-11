# ============================================
# File: hccvn-runtime/services/auth-service/app/models/sessions.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): datetime, sqlalchemy, app.models.user
# Imports (VI): datetime, sqlalchemy, app.models.user
# Functions (EN): none
# Functions (VI): none
# Classes (EN): SessionToken, MfaToken, RateLimitCounter
# Classes (VI): SessionToken, MfaToken, RateLimitCounter
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
Session, MFA, and rate limit tracking models.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, Index
from app.models.user import Base

class SessionToken(Base):
    __tablename__ = "session_tokens"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    refresh_token = Column(String(500), nullable=False, unique=True, index=True)
    user_agent = Column(String(255), nullable=True)
    ip_address = Column(String(45), nullable=True)
    expires_at = Column(DateTime, nullable=False, index=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)
    revoked = Column(Boolean, nullable=False, default=False, index=True)


class MfaToken(Base):
    __tablename__ = "mfa_tokens"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    secret = Column(String(255), nullable=False)
    backup_codes = Column(String(1000), nullable=True)
    enabled = Column(Boolean, nullable=False, default=False, index=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)


class RateLimitCounter(Base):
    __tablename__ = "rate_limit_counters"
    __table_args__ = (
        Index("ix_rate_limit_identity_window", "identity", "window_start"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    identity = Column(String(255), nullable=False)  # user_id or IP or api_key
    route = Column(String(255), nullable=False)
    window_start = Column(DateTime, nullable=False, index=True)
    window_end = Column(DateTime, nullable=False, index=True)
    count = Column(Integer, nullable=False, default=0)
    limit = Column(Integer, nullable=False, default=100)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)