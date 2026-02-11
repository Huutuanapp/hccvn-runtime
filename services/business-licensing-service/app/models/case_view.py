# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/models/case_view.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): dataclasses, datetime, typing, enum
# Imports (VI): dataclasses, datetime, typing, enum
# Functions (EN): freeze_case_snapshot
# Functions (VI): freeze_case_snapshot
# Classes (EN): ProcedureType, ProcedureStatus, BeneficialOwnerSnapshot, BusinessLineSnapshot, DeficiencySnapshot, ReviewSnapshot, AuthenticationSnapshot, CaseView
# Classes (VI): ProcedureType, ProcedureStatus, BeneficialOwnerSnapshot, BusinessLineSnapshot, DeficiencySnapshot, ReviewSnapshot, AuthenticationSnapshot, CaseView
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/business-licensing-service/app/models/case_view.py

Purpose (EN):
Read-only case view models for displaying procedure status and results to users.
Represents final state snapshot without modification capability.

Purpose (VI):
Mô hình xem hồ sơ chỉ đọc để hiển thị trạng thái thủ tục và kết quả cho người dùng.
Đại diện cho ảnh chụp trạng thái cuối cùng mà không thể sửa đổi.

ADDITIVE ONLY - No schema or business rule changes.
CHỈ BỔ SUNG - Không thay đổi lược đồ hoặc quy tắc kinh doanh.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional, Dict, Any
from enum import Enum


class ProcedureType(str, Enum):
    """Procedure classification - read-only enumeration of valid procedure types."""
    REGISTRATION = "REGISTRATION"  # UC-01
    AMENDMENT = "AMENDMENT"  # UC-02
    TERMINATION = "TERMINATION"  # UC-03
    AUTHORIZATION = "AUTHORIZATION"  # UC-04


class ProcedureStatus(str, Enum):
    """Status progression for procedure lifecycle - read-only, informational only."""
    DRAFT = "DRAFT"  # Chưa nộp
    SUBMITTED = "SUBMITTED"  # Đã nộp
    UNDER_REVIEW = "UNDER_REVIEW"  # Đang xử lý
    APPROVED_PENDING_SIGNATURE = "APPROVED_PENDING_SIGNATURE"  # Đã phê duyệt, chờ ký
    REJECTED = "REJECTED"  # Từ chối
    COMPLETED = "COMPLETED"  # Hoàn tất


@dataclass(frozen=True)
class BeneficialOwnerSnapshot:
    """Immutable snapshot of beneficial owner information."""
    citizen_id: str
    full_name: str
    ownership_percentage: float
    control_method: str
    date_of_birth: Optional[str] = None
    nationality: Optional[str] = None
    residential_address: Optional[str] = None


@dataclass(frozen=True)
class BusinessLineSnapshot:
    """Immutable snapshot of business line code and description."""
    code: str
    description_vi: str
    description_en: str
    is_licensed: bool = False
    requires_condition: bool = False


@dataclass(frozen=True)
class DeficiencySnapshot:
    """Immutable snapshot of a single deficiency item."""
    code: str
    category: str
    description_vi: str
    description_en: str
    legal_basis: str
    instruction_vi: str
    required: bool


@dataclass(frozen=True)
class ReviewSnapshot:
    """Immutable snapshot of review decision and details."""
    review_id: str
    procedure_id: str
    decision: str  # APPROVED, REJECTED, NEED_MORE_INFO
    reason: str
    decided_by_role: str
    decided_at: datetime
    sla_due_at: datetime


@dataclass(frozen=True)
class AuthenticationSnapshot:
    """Immutable snapshot of electronic authentication data."""
    citizen_id: str
    full_name: str
    method: str  # BIOMETRIC, OTP, PKI
    timestamp: datetime
    status: str  # VALID_LEVEL_4, VALID_LEVEL_3


@dataclass(frozen=True)
class CaseView:
    """
    Read-only case view: immutable snapshot of procedure status and result.
    Freezes all data - no modification possible after instantiation.
    
    Xem hồ sơ chỉ đọc: ảnh chụp bất biến của trạng thái thủ tục và kết quả.
    Khóa tất cả dữ liệu - không thể sửa đổi sau khi tạo.
    """
    # Identification
    procedure_id: str
    procedure_type: str  # REGISTRATION, AMENDMENT, TERMINATION, AUTHORIZATION
    status: str  # Status from ProcedureStatus enum
    created_at: datetime
    submitted_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # Enterprise/Representative info
    registration_id: Optional[str] = None
    enterprise_name: Optional[str] = None
    tin: Optional[str] = None
    registered_address: Optional[str] = None
    submitter_citizen_id: Optional[str] = None
    submitter_full_name: Optional[str] = None
    
    # Request data (snapshot)
    request_summary: Dict[str, Any] = field(default_factory=dict)
    
    # Beneficial owners (if applicable)
    beneficial_owners: List[BeneficialOwnerSnapshot] = field(default_factory=list)
    
    # Business lines (if applicable)
    business_lines: List[BusinessLineSnapshot] = field(default_factory=list)
    
    # Result status and deficiencies
    result_status: Optional[str] = None  # APPROVED_PENDING_SIGNATURE, REQUEST_ADDITIONAL_DOCUMENTS, REJECTED
    deficiencies: List[DeficiencySnapshot] = field(default_factory=list)
    
    # Review history
    reviews: List[ReviewSnapshot] = field(default_factory=list)
    
    # Authentication (if electronic submission)
    authentication: Optional[AuthenticationSnapshot] = None
    
    # Signing metadata (if approved)
    signing_status: Optional[str] = None
    signing_type: Optional[str] = None
    
    # Validation/audit trail
    validation_passed: bool = True
    validation_errors: List[str] = field(default_factory=list)
    audit_log_entries: int = 0


def freeze_case_snapshot(procedure_id: str, data: Dict[str, Any]) -> CaseView:
    """
    Factory function to create immutable case view from procedure data.
    Converts mutable dictionaries to frozen dataclass snapshots.
    
    Hàm tạo để tạo ảnh chụp hồ sơ bất biến từ dữ liệu thủ tục.
    Chuyển đổi từ điển có thể thay đổi thành ảnh chụp lớp dữ liệu đã đóng.
    """
    beneficial_owners = [
        BeneficialOwnerSnapshot(**owner)
        for owner in data.get("beneficial_owners", [])
    ]
    
    business_lines = [
        BusinessLineSnapshot(**line)
        for line in data.get("business_lines", [])
    ]
    
    deficiencies = [
        DeficiencySnapshot(**deficiency)
        for deficiency in data.get("deficiencies", [])
    ]
    
    reviews = [
        ReviewSnapshot(**review)
        for review in data.get("reviews", [])
    ]
    
    auth_data = data.get("authentication")
    authentication = AuthenticationSnapshot(**auth_data) if auth_data else None
    
    return CaseView(
        procedure_id=procedure_id,
        procedure_type=data.get("procedure_type"),
        status=data.get("status"),
        created_at=data.get("created_at"),
        submitted_at=data.get("submitted_at"),
        completed_at=data.get("completed_at"),
        registration_id=data.get("registration_id"),
        enterprise_name=data.get("enterprise_name"),
        tin=data.get("tin"),
        registered_address=data.get("registered_address"),
        submitter_citizen_id=data.get("submitter_citizen_id"),
        submitter_full_name=data.get("submitter_full_name"),
        request_summary=data.get("request_summary", {}),
        beneficial_owners=beneficial_owners,
        business_lines=business_lines,
        result_status=data.get("result_status"),
        deficiencies=deficiencies,
        reviews=reviews,
        authentication=authentication,
        signing_status=data.get("signing_status"),
        signing_type=data.get("signing_type"),
        validation_passed=data.get("validation_passed", True),
        validation_errors=data.get("validation_errors", []),
        audit_log_entries=data.get("audit_log_entries", 0)
    )