# ============================================
# File: hccvn-runtime/services/user-service/app/schemas/user.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pydantic, typing, datetime
# Imports (VI): pydantic, typing, datetime
# Functions (EN): none
# Functions (VI): none
# Classes (EN): UserProfileResponse, UserProfileUpdate, AIContextResponse
# Classes (VI): UserProfileResponse, UserProfileUpdate, AIContextResponse
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/user-service/app/schemas/user.py
"""
Purpose:
EN:
- Client-facing DTOs for user profile & AI context (READ-ONLY).
- Identity and governance are injected by system, NOT client.

VI:
- DTO phía client cho hồ sơ người dùng & bối cảnh AI (CHỈ ĐỌC).
- Identity và governance do hệ thống gắn, KHÔNG nhận từ client.
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


# =========================
# USER PROFILE
# =========================

class UserProfileResponse(BaseModel):
    """
    EN: Read-only user profile returned to client
    VI: Hồ sơ người dùng trả về cho client (chỉ đọc)
    """
    department: Optional[str]
    position: Optional[str]
    consent_ai_learning: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserProfileUpdate(BaseModel):
    """
    EN: Fields user is allowed to update
    VI: Các trường người dùng được phép cập nhật
    """
    department: Optional[str] = Field(None)
    position: Optional[str] = Field(None)
    consent_ai_learning: Optional[bool] = Field(None)


# =========================
# AI CONTEXT (READ-ONLY)
# =========================

class AIContextResponse(BaseModel):
    """
    EN:
    - READ-ONLY AI learning context.
    - No mutation allowed from client.

    VI:
    - Bối cảnh học tập AI CHỈ ĐỌC.
    - Client không được phép chỉnh sửa.
    """
    confidence_score: float
    last_feedback: Optional[datetime]
    ai_context: Dict[str, Any]

    class Config:
        from_attributes = True