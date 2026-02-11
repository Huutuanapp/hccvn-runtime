# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/models/ui_mapping.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing
# Imports (VI): typing
# Functions (EN): get_procedure_display, get_result_status_display, get_deficiency_display
# Functions (VI): get_procedure_display, get_result_status_display, get_deficiency_display
# Classes (EN): none
# Classes (VI): none
# Variables (EN): UC_PROCEDURE_MAPPING, RESULT_STATUS_MAPPING, PROCEDURE_STATUS_MAPPING, DEFICIENCY_CATEGORY_MAPPING, DEFICIENCY_ITEMS_MAPPING, REPRESENTATIVE_TYPE_MAPPING, AUTHORIZATION_SCOPE_MAPPING, SUBMISSION_METHOD_MAPPING, AMENDMENT_TYPE_MAPPING, TERMINATION_REASON_MAPPING
# Variables (VI): UC_PROCEDURE_MAPPING, RESULT_STATUS_MAPPING, PROCEDURE_STATUS_MAPPING, DEFICIENCY_CATEGORY_MAPPING, DEFICIENCY_ITEMS_MAPPING, REPRESENTATIVE_TYPE_MAPPING, AUTHORIZATION_SCOPE_MAPPING, SUBMISSION_METHOD_MAPPING, AMENDMENT_TYPE_MAPPING, TERMINATION_REASON_MAPPING
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/business-licensing-service/app/models/ui_mapping.py

Purpose (EN):
Vietnamese language mappings for UI display of business process status, results, and deficiencies.
Read-only reference data for frontend consumption.

Purpose (VI):
Bản đồ ngôn ngữ Tiếng Việt cho hiển thị trạng thái quy trình kinh doanh, kết quả và thiếu sót.
Dữ liệu tham chiếu chỉ đọc để giao diện người dùng sử dụng.

ADDITIVE ONLY - No schema modifications.
CHỈ BỔ SUNG - Không sửa đổi lược đồ.
"""

from typing import Dict, Tuple

# ==============================================================================
# PROCEDURE TYPES (UC Classification)
# ==============================================================================

UC_PROCEDURE_MAPPING: Dict[str, Tuple[str, str]] = {
    "REGISTRATION": ("UC-01: Đăng ký kinh doanh ban đầu", "UC-01: Initial Business Registration"),
    "AMENDMENT": ("UC-02: Thay đổi nội dung đăng ký", "UC-02: Business Amendment"),
    "TERMINATION": ("UC-03: Chấm dứt / Giải thể kinh doanh", "UC-03: Termination / Dissolution"),
    "AUTHORIZATION": ("UC-04: Ủy quyền / Đại diện", "UC-04: Authorization / Representation"),
}


# ==============================================================================
# RESULT STATUS (Outcome after HITL Review)
# ==============================================================================

RESULT_STATUS_MAPPING: Dict[str, Tuple[str, str]] = {
    "APPROVED_PENDING_SIGNATURE": (
        "Phê duyệt, chờ ký",
        "Approved, Awaiting Signature"
    ),
    "REQUEST_ADDITIONAL_DOCUMENTS": (
        "Yêu cầu bổ sung tài liệu",
        "Request Additional Documents"
    ),
    "REJECTED": (
        "Từ chối",
        "Rejected"
    ),
}


# ==============================================================================
# PROCEDURE STATUS (Lifecycle)
# ==============================================================================

PROCEDURE_STATUS_MAPPING: Dict[str, Tuple[str, str]] = {
    "DRAFT": ("Bản nháp", "Draft"),
    "SUBMITTED": ("Đã nộp", "Submitted"),
    "UNDER_REVIEW": ("Đang xử lý", "Under Review"),
    "APPROVED_PENDING_SIGNATURE": ("Phê duyệt, chờ ký", "Approved, Awaiting Signature"),
    "REJECTED": ("Từ chối", "Rejected"),
    "COMPLETED": ("Hoàn tất", "Completed"),
}


# ==============================================================================
# DEFICIENCY CATEGORIES
# ==============================================================================

DEFICIENCY_CATEGORY_MAPPING: Dict[str, Tuple[str, str]] = {
    "IDENTIFICATION": ("Giấy tờ định danh", "Identification Document"),
    "AUTHORIZATION": ("Giấy ủy quyền", "Authorization Document"),
    "LEGAL_DOCUMENT": ("Điều lệ / Hợp đồng", "Charter / Contract"),
    "BUSINESS_SCOPE": ("Ngành nghề kinh doanh", "Business Scope"),
    "CAPITAL": ("Vốn điều lệ", "Registered Capital"),
    "ADDRESS": ("Địa chỉ trụ sở", "Registered Address"),
    "OTHER": ("Khác", "Other"),
}


# ==============================================================================
# COMMON DEFICIENCY ITEMS (7 most frequent in Vietnam licensing)
# ==============================================================================

DEFICIENCY_ITEMS_MAPPING: Dict[str, Dict[str, str]] = {
    "ID_MISSING_CCCD": {
        "code": "ID_MISSING_CCCD",
        "category_vi": "Giấy tờ định danh",
        "description_vi": "Thiếu bản sao CCCD/CMND của người đại diện",
        "description_en": "Missing copy of representative's citizen ID",
        "legal_basis": "Luật Doanh nghiệp 2020, Điều 22, Khoản 1",
        "instruction_vi": "Nộp bản sao có công chứng của CCCD hoặc CMND (cả 2 mặt)",
    },
    "AUTH_INVALID_POA": {
        "code": "AUTH_INVALID_POA",
        "category_vi": "Giấy ủy quyền",
        "description_vi": "Giấy ủy quyền không hợp lệ hoặc quá hạn",
        "description_en": "Power of attorney invalid or expired",
        "legal_basis": "Bộ luật Dân sự 2015, Điều 126-128",
        "instruction_vi": "Cấp giấy ủy quyền mới, công chứng, và nộp bản sao",
    },
    "LEGAL_MISSING_CHARTER": {
        "code": "LEGAL_MISSING_CHARTER",
        "category_vi": "Điều lệ / Hợp đồng",
        "description_vi": "Thiếu Điều lệ tổ chức và hoạt động",
        "description_en": "Missing Charter of Organization and Operation",
        "legal_basis": "Luật Doanh nghiệp 2020, Điều 23, Khoản 2",
        "instruction_vi": "Nộp bản sao Điều lệ kèm chữ ký & dấu của doanh nghiệp",
    },
    "BUSINESS_CONDITIONAL_CERT": {
        "code": "BUSINESS_CONDITIONAL_CERT",
        "category_vi": "Ngành nghề kinh doanh",
        "description_vi": "Ngành nghề kinh doanh cần có giấy phép riêng, chưa cung cấp giấy phép",
        "description_en": "Business line requires separate license, not yet provided",
        "legal_basis": "Nghị định 01/2021/NĐ-CP, Phụ lục I-9",
        "instruction_vi": "Liên hệ cơ quan cấp phép ngành, xin cấp giấy phép, và nộp bản sao",
    },
    "CAPITAL_INSUFFICIENT_PROOF": {
        "code": "CAPITAL_INSUFFICIENT_PROOF",
        "category_vi": "Vốn điều lệ",
        "description_vi": "Không có chứng minh về đóng vốn đầy đủ",
        "description_en": "No proof of sufficient capital contribution",
        "legal_basis": "Luật Doanh nghiệp 2020, Điều 25",
        "instruction_vi": "Nộp hóa đơn ngân hàng hoặc chứng từ chuyển khoản vốn",
    },
    "ADDRESS_NO_PROOF": {
        "code": "ADDRESS_NO_PROOF",
        "category_vi": "Địa chỉ trụ sở",
        "description_vi": "Không có chứng minh quyền sử dụng địa chỉ trụ sở",
        "description_en": "No proof of right to use registered address",
        "legal_basis": "Luật Doanh nghiệp 2020, Điều 21",
        "instruction_vi": "Nộp hợp đồng thuê, chứng chỉ quyền sử dụng đất, hoặc giấy phép của chủ nhà",
    },
    "OTHER_MISSING_SIGNATURE": {
        "code": "OTHER_MISSING_SIGNATURE",
        "category_vi": "Khác",
        "description_vi": "Thiếu chữ ký hoặc dấu trên một số tài liệu",
        "description_en": "Missing signature or seal on some documents",
        "legal_basis": "Nghị định 01/2021/NĐ-CP, Điều 43",
        "instruction_vi": "Ký lại, đóng dấu các tài liệu và nộp bản sửa đổi",
    },
}


# ==============================================================================
# REPRESENTATIVE TYPES (UC-04)
# ==============================================================================

REPRESENTATIVE_TYPE_MAPPING: Dict[str, Tuple[str, str]] = {
    "LEGAL_REPRESENTATIVE": ("Đại diện pháp luật", "Legal Representative"),
    "POWER_OF_ATTORNEY": ("Người được ủy quyền (Giấy ủy quyền)", "Power of Attorney Holder"),
    "BOARD_MEMBER": ("Thành viên Hội đồng quản trị", "Board Member"),
    "DIRECTOR": ("Giám đốc", "Director"),
}


# ==============================================================================
# AUTHORIZATION SCOPES (UC-04)
# ==============================================================================

AUTHORIZATION_SCOPE_MAPPING: Dict[str, Tuple[str, str]] = {
    "FULL_REPRESENTATION": ("Đại diện toàn quyền", "Full Representation"),
    "TRANSACTION_SIGNATORY": ("Ký kết giao dịch", "Transaction Signatory"),
    "LEGAL_REPRESENTATION": ("Đại diện trong tố tụng", "Legal Representation in Court"),
    "CUSTOM": ("Phạm vi tùy chỉnh", "Custom Scope"),
}


# ==============================================================================
# SUBMISSION METHODS
# ==============================================================================

SUBMISSION_METHOD_MAPPING: Dict[str, Tuple[str, str]] = {
    "PAPER": ("Nộp giấy", "Paper Submission"),
    "ELECTRONIC": ("Nộp điện tử", "Electronic Submission"),
}


# ==============================================================================
# AMENDMENT TYPES (UC-02)
# ==============================================================================

AMENDMENT_TYPE_MAPPING: Dict[str, Tuple[str, str]] = {
    "OWNER_CHANGE": ("Thay đổi chủ sở hữu", "Beneficial Owner Change"),
    "BUSINESS_LINE_CHANGE": ("Thay đổi ngành nghề", "Business Line Change"),
    "GENERAL_INFO": ("Cập nhật thông tin chung", "General Information Update"),
    "LEGAL_REPRESENTATIVE_CHANGE": ("Thay đổi đại diện pháp luật", "Legal Representative Change"),
    "ADDRESS_CHANGE": ("Thay đổi địa chỉ trụ sở", "Address Change"),
}


# ==============================================================================
# TERMINATION REASONS (UC-03)
# ==============================================================================

TERMINATION_REASON_MAPPING: Dict[str, Tuple[str, str]] = {
    "VOLUNTARY": ("Giải thể tự nguyện", "Voluntary Dissolution"),
    "BANKRUPTCY": ("Phá sản", "Bankruptcy"),
    "MERGER_CONSOLIDATION": ("Sáp nhập / Hợp nhất", "Merger / Consolidation"),
    "LEGAL_DISSOLUTION": ("Giải thể theo quyết định pháp luật", "Legal Dissolution"),
}


# ==============================================================================
# HELPER FUNCTIONS
# ==============================================================================

def get_procedure_display(procedure_type: str, lang: str = "vi") -> str:
    """Get Vietnamese or English display name for procedure type."""
    if procedure_type not in UC_PROCEDURE_MAPPING:
        return procedure_type
    mapping = UC_PROCEDURE_MAPPING[procedure_type]
    return mapping[0] if lang == "vi" else mapping[1]


def get_result_status_display(status: str, lang: str = "vi") -> str:
    """Get Vietnamese or English display name for result status."""
    if status not in RESULT_STATUS_MAPPING:
        return status
    mapping = RESULT_STATUS_MAPPING[status]
    return mapping[0] if lang == "vi" else mapping[1]


def get_deficiency_display(deficiency_code: str, lang: str = "vi") -> Dict[str, str]:
    """Get full deficiency display information."""
    if deficiency_code not in DEFICIENCY_ITEMS_MAPPING:
        return {"code": deficiency_code, "description": deficiency_code}
    
    item = DEFICIENCY_ITEMS_MAPPING[deficiency_code]
    return {
        "code": item["code"],
        "category": item["category_vi"] if lang == "vi" else item.get("category_en", item["category_vi"]),
        "description": item["description_vi"] if lang == "vi" else item["description_en"],
        "legal_basis": item["legal_basis"],
        "instruction": item["instruction_vi"] if lang == "vi" else item.get("instruction_en", item["instruction_vi"]),
    }