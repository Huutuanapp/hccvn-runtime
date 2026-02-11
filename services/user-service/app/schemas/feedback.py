# ============================================
# File: hccvn-runtime/services/user-service/app/schemas/feedback.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, datetime, enum, pydantic
# Imports (VI): typing, datetime, enum, pydantic
# Functions (EN): none
# Functions (VI): none
# Classes (EN): FeedbackLabel, RecordType, FeedbackCreateRequest, FeedbackResponse, FeedbackListResponse, FeedbackStatsResponse
# Classes (VI): FeedbackLabel, RecordType, FeedbackCreateRequest, FeedbackResponse, FeedbackListResponse, FeedbackStatsResponse
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/user-service/app/schemas/feedback.py
"""
Purpose:
EN:
- Schemas for HUMAN feedback only.
- Identity, confidence scoring, dataset linkage are system-owned.

VI:
- Schema cho PHẢN HỒI CON NGƯỜI.
- Identity, chấm điểm AI, liên kết dataset do hệ thống quản lý.
"""

from typing import Optional, List
from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field


class FeedbackLabel(str, Enum):
    correct = "correct"
    incorrect = "incorrect"
    partial = "partial"
    unclear = "unclear"


class RecordType(str, Enum):
    document = "document"
    procedure = "procedure"
    classification = "classification"


# =========================
# REQUEST
# =========================

class FeedbackCreateRequest(BaseModel):
    """
    EN:
    - User submits feedback ONLY.
    - No identity, no confidence, no governance.

    VI:
    - Người dùng CHỈ gửi phản hồi.
    - Không identity, không chấm điểm, không governance.
    """
    record_id: str = Field(..., min_length=1)
    record_type: RecordType
    feedback_label: FeedbackLabel
    notes: Optional[str] = Field(None, max_length=1000)


# =========================
# RESPONSE
# =========================

class FeedbackResponse(BaseModel):
    """
    EN: Feedback returned to client
    VI: Phản hồi trả về client
    """
    record_id: str
    record_type: str
    feedback_label: str
    notes: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class FeedbackListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: List[FeedbackResponse]


class FeedbackStatsResponse(BaseModel):
    total_feedback: int
    by_label: dict[str, int]
    by_record_type: dict[str, int]
    last_feedback_at: Optional[datetime]