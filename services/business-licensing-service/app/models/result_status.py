# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/models/result_status.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): enum, typing, dataclasses, datetime
# Imports (VI): enum, typing, dataclasses, datetime
# Functions (EN): none
# Functions (VI): none
# Classes (EN): ResultStatus, DeficiencyCategory, DeficiencyItem, ResultSummary
# Classes (VI): ResultStatus, DeficiencyCategory, DeficiencyItem, ResultSummary
# Variables (EN): COMMON_DEFICIENCIES
# Variables (VI): COMMON_DEFICIENCIES
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/business-licensing-service/app/models/result_status.py

Purpose (EN):
Vietnam-specific result status and deficiency classification models for business licensing procedures.
These models represent the real-world outcomes after HITL review and decision.

Purpose (VI):
Mô hình trạng thái kết quả và phân loại thiếu sót theo thực tiễn Việt Nam cho thủ tục cấp phép kinh doanh.
Các mô hình này đại diện cho kết quả thực tế sau khi đánh giá và quyết định của con người.

ADDITIVE ONLY - Does not modify existing Phase 5/6 logic.
CHỈ BỔ SUNG - Không sửa đổi logic Giai đoạn 5/6 hiện có.
"""

from enum import Enum
from typing import List, Optional
from dataclasses import dataclass, field
from datetime import datetime


class ResultStatus(str, Enum):
    """
    Vietnam practical outcome statuses for business licensing procedures.
    Trạng thái kết quả thực tiễn Việt Nam cho thủ tục cấp phép kinh doanh.
    
    EN: These statuses represent the final administrative decision after HITL review.
    VI: Các trạng thái này đại diện cho quyết định hành chính cuối cùng sau đánh giá của con người.
    """
    
    APPROVED_PENDING_SIGNATURE = "APPROVED_PENDING_SIGNATURE"
    """
    EN: Application approved; awaiting authorized signature for certificate issuance.
    VI: Hồ sơ đã được phê duyệt; chờ chữ ký có thẩm quyền để cấp giấy chứng nhận.
    """
    
    REQUEST_ADDITIONAL_DOCUMENTS = "REQUEST_ADDITIONAL_DOCUMENTS"
    """
    EN: Application has deficiencies; applicant must submit additional documents.
    VI: Hồ sơ còn thiếu sót; người đăng ký phải bổ sung tài liệu.
    """
    
    REJECTED = "REJECTED"
    """
    EN: Application rejected due to legal violations or non-compliance.
    VI: Hồ sơ bị từ chối do vi phạm pháp luật hoặc không đủ điều kiện.
    """


class DeficiencyCategory(str, Enum):
    """
    Standardized categories for document/information deficiencies.
    Danh mục chuẩn hóa cho các thiếu sót tài liệu/thông tin.
    
    EN: These categories align with Vietnam Enterprise Law and related regulations.
    VI: Các danh mục này phù hợp với Luật Doanh nghiệp Việt Nam và các quy định liên quan.
    """
    
    IDENTIFICATION = "IDENTIFICATION"
    """
    EN: Personal identification documents (CCCD, passport, etc.)
    VI: Giấy tờ định danh cá nhân (CCCD, hộ chiếu, v.v.)
    """
    
    AUTHORIZATION = "AUTHORIZATION"
    """
    EN: Power of attorney, legal representative authorization.
    VI: Giấy ủy quyền, giấy tờ ủy quyền đại diện hợp pháp.
    """
    
    LEGAL_DOCUMENT = "LEGAL_DOCUMENT"
    """
    EN: Company charter, partnership agreement, notarized documents.
    VI: Điều lệ công ty, hợp đồng hợp tác, tài liệu công chứng.
    """
    
    BUSINESS_SCOPE = "BUSINESS_SCOPE"
    """
    EN: Business lines, conditional business certificates.
    VI: Ngành nghề kinh doanh, giấy chứng nhận đủ điều kiện kinh doanh có điều kiện.
    """
    
    CAPITAL = "CAPITAL"
    """
    EN: Charter capital, capital contribution evidence.
    VI: Vốn điều lệ, chứng từ góp vốn.
    """
    
    ADDRESS = "ADDRESS"
    """
    EN: Business address proof, lease agreement.
    VI: Giấy tờ chứng minh địa chỉ kinh doanh, hợp đồng thuê.
    """
    
    OTHER = "OTHER"
    """
    EN: Other administrative or technical deficiencies.
    VI: Các thiếu sót hành chính hoặc kỹ thuật khác.
    """


@dataclass(frozen=True)
class DeficiencyItem:
    """
    Immutable deficiency item with structured metadata.
    Mục thiếu sót bất biến với siêu dữ liệu có cấu trúc.
    
    EN: Each deficiency must be explicit, auditable, and actionable.
    VI: Mỗi thiếu sót phải rõ ràng, có thể kiểm toán và khắc phục được.
    """
    
    code: str
    """
    EN: Deterministic deficiency code (e.g., "ID_MISSING_CCCD", "AUTH_INVALID_POA").
    VI: Mã thiếu sót xác định (ví dụ: "ID_MISSING_CCCD", "AUTH_INVALID_POA").
    """
    
    category: DeficiencyCategory
    """
    EN: Standardized category for grouping and reporting.
    VI: Danh mục chuẩn hóa để nhóm và báo cáo.
    """
    
    description_vi: str
    """
    EN: Official Vietnamese description (formal administrative tone).
    VI: Mô tả tiếng Việt chính thức (giọng điệu hành chính trang trọng).
    """
    
    description_en: str
    """
    EN: English description for reference.
    VI: Mô tả tiếng Anh để tham khảo.
    """
    
    legal_basis: str
    """
    EN: Legal reference (Law/Decree/Circular with article).
    VI: Căn cứ pháp lý (Luật/Nghị định/Thông tư kèm điều khoản).
    Example: "Luật Doanh nghiệp 2020, Điều 22, Khoản 1"
    """
    
    instruction_vi: str
    """
    EN: Clear instruction on how to fix the deficiency (Vietnamese).
    VI: Hướng dẫn rõ ràng cách khắc phục thiếu sót (tiếng Việt).
    """
    
    required: bool
    """
    EN: Whether this deficiency is mandatory to resolve (True) or optional (False).
    VI: Thiếu sót này bắt buộc phải khắc phục (True) hay tùy chọn (False).
    """


@dataclass
class ResultSummary:
    """
    Complete result summary after HITL decision.
    Tóm tắt kết quả đầy đủ sau quyết định của con người.
    
    EN: This model bridges HITL decision to Vietnam administrative outcomes.
    VI: Mô hình này kết nối quyết định HITL với kết quả hành chính Việt Nam.
    """
    
    result_status: ResultStatus
    """
    EN: Final administrative decision status.
    VI: Trạng thái quyết định hành chính cuối cùng.
    """
    
    deficiencies: List[DeficiencyItem] = field(default_factory=list)
    """
    EN: List of deficiencies (empty if APPROVED_PENDING_SIGNATURE).
    VI: Danh sách thiếu sót (rỗng nếu APPROVED_PENDING_SIGNATURE).
    """
    
    legal_notes: Optional[str] = None
    """
    EN: Additional legal notes or context (optional).
    VI: Ghi chú pháp lý bổ sung hoặc ngữ cảnh (tùy chọn).
    """
    
    deadline_for_response: Optional[datetime] = None
    """
    EN: Deadline for applicant to respond (only for REQUEST_ADDITIONAL_DOCUMENTS).
    VI: Hạn chót để người đăng ký phản hồi (chỉ cho REQUEST_ADDITIONAL_DOCUMENTS).
    """
    
    decided_by: Optional[str] = None
    """
    EN: Officer who made the final decision (for audit trail).
    VI: Cán bộ đưa ra quyết định cuối cùng (để kiểm toán).
    """
    
    decided_at: Optional[datetime] = None
    """
    EN: Timestamp of decision.
    VI: Thời điểm quyết định.
    """
    
    def __post_init__(self):
        """
        Validate result summary consistency.
        Xác thực tính nhất quán của tóm tắt kết quả.
        """
        # EN: APPROVED status must have no deficiencies
        # VI: Trạng thái APPROVED phải không có thiếu sót
        if self.result_status == ResultStatus.APPROVED_PENDING_SIGNATURE:
            if self.deficiencies:
                raise ValueError(
                    "APPROVED_PENDING_SIGNATURE cannot have deficiencies / "
                    "APPROVED_PENDING_SIGNATURE không thể có thiếu sót"
                )
        
        # EN: REQUEST_ADDITIONAL must have deficiencies
        # VI: REQUEST_ADDITIONAL phải có thiếu sót
        if self.result_status == ResultStatus.REQUEST_ADDITIONAL_DOCUMENTS:
            if not self.deficiencies:
                raise ValueError(
                    "REQUEST_ADDITIONAL_DOCUMENTS must have at least one deficiency / "
                    "REQUEST_ADDITIONAL_DOCUMENTS phải có ít nhất một thiếu sót"
                )
            if not self.deadline_for_response:
                raise ValueError(
                    "REQUEST_ADDITIONAL_DOCUMENTS must have deadline_for_response / "
                    "REQUEST_ADDITIONAL_DOCUMENTS phải có deadline_for_response"
                )
    
    def to_dict(self) -> dict:
        """
        Convert to dictionary for JSON serialization.
        Chuyển đổi sang từ điển để tuần tự hóa JSON.
        """
        return {
            "result_status": self.result_status.value,
            "deficiencies": [
                {
                    "code": d.code,
                    "category": d.category.value,
                    "description_vi": d.description_vi,
                    "description_en": d.description_en,
                    "legal_basis": d.legal_basis,
                    "instruction_vi": d.instruction_vi,
                    "required": d.required,
                }
                for d in self.deficiencies
            ],
            "legal_notes": self.legal_notes,
            "deadline_for_response": (
                self.deadline_for_response.isoformat() 
                if self.deadline_for_response else None
            ),
            "decided_by": self.decided_by,
            "decided_at": (
                self.decided_at.isoformat() 
                if self.decided_at else None
            ),
        }


# EN: Predefined common deficiency items (Vietnam reality)
# VI: Các mục thiếu sót phổ biến được định nghĩa trước (thực tế Việt Nam)

COMMON_DEFICIENCIES = {
    "ID_MISSING_CCCD": DeficiencyItem(
        code="ID_MISSING_CCCD",
        category=DeficiencyCategory.IDENTIFICATION,
        description_vi="Thiếu bản sao Căn cước công dân (CCCD) của người đại diện pháp luật",
        description_en="Missing copy of Citizen Identity Card (CCCD) of legal representative",
        legal_basis="Luật Doanh nghiệp 2020, Điều 22, Khoản 1",
        instruction_vi="Nộp bản sao có công chứng hoặc chứng thực CCCD của người đại diện pháp luật",
        required=True,
    ),
    
    "AUTH_INVALID_POA": DeficiencyItem(
        code="AUTH_INVALID_POA",
        category=DeficiencyCategory.AUTHORIZATION,
        description_vi="Giấy ủy quyền không hợp lệ hoặc hết hạn",
        description_en="Invalid or expired power of attorney",
        legal_basis="Bộ luật Dân sự 2015, Điều 141",
        instruction_vi="Nộp giấy ủy quyền mới có công chứng hoặc chứng thực, còn hiệu lực",
        required=True,
    ),
    
    "LEGAL_MISSING_CHARTER": DeficiencyItem(
        code="LEGAL_MISSING_CHARTER",
        category=DeficiencyCategory.LEGAL_DOCUMENT,
        description_vi="Thiếu Điều lệ công ty hoặc Điều lệ không đúng mẫu",
        description_en="Missing company charter or charter not in correct format",
        legal_basis="Luật Doanh nghiệp 2020, Điều 24",
        instruction_vi="Nộp Điều lệ công ty theo đúng mẫu quy định, có chữ ký của các thành viên",
        required=True,
    ),
    
    "BUSINESS_CONDITIONAL_CERT": DeficiencyItem(
        code="BUSINESS_CONDITIONAL_CERT",
        category=DeficiencyCategory.BUSINESS_SCOPE,
        description_vi="Thiếu Giấy chứng nhận đủ điều kiện kinh doanh ngành nghề có điều kiện",
        description_en="Missing certificate of eligibility for conditional business line",
        legal_basis="Nghị định 01/2021/NĐ-CP",
        instruction_vi="Nộp Giấy chứng nhận đủ điều kiện do cơ quan có thẩm quyền cấp",
        required=True,
    ),
    
    "CAPITAL_INSUFFICIENT_PROOF": DeficiencyItem(
        code="CAPITAL_INSUFFICIENT_PROOF",
        category=DeficiencyCategory.CAPITAL,
        description_vi="Chứng từ góp vốn không đủ hoặc không rõ ràng",
        description_en="Capital contribution evidence insufficient or unclear",
        legal_basis="Luật Doanh nghiệp 2020, Điều 47",
        instruction_vi="Nộp chứng từ góp vốn hợp lệ (sao kê ngân hàng, biên bản bàn giao tài sản)",
        required=True,
    ),
    
    "ADDRESS_NO_PROOF": DeficiencyItem(
        code="ADDRESS_NO_PROOF",
        category=DeficiencyCategory.ADDRESS,
        description_vi="Thiếu giấy tờ chứng minh địa chỉ trụ sở",
        description_en="Missing proof of business address",
        legal_basis="Luật Doanh nghiệp 2020, Điều 23",
        instruction_vi="Nộp hợp đồng thuê hoặc giấy chứng nhận quyền sử dụng đất tại địa chỉ trụ sở",
        required=True,
    ),
    
    "OTHER_MISSING_SIGNATURE": DeficiencyItem(
        code="OTHER_MISSING_SIGNATURE",
        category=DeficiencyCategory.OTHER,
        description_vi="Thiếu chữ ký hoặc đóng dấu trên một số tài liệu",
        description_en="Missing signature or seal on some documents",
        legal_basis="Luật Doanh nghiệp 2020",
        instruction_vi="Ký tên và đóng dấu (nếu có) vào các tài liệu chưa có chữ ký",
        required=True,
    ),
}