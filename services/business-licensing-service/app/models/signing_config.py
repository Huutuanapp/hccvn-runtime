# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/models/signing_config.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): enum, typing, dataclasses, datetime
# Imports (VI): enum, typing, dataclasses, datetime
# Functions (EN): none
# Functions (VI): none
# Classes (EN): SignerRole, ApprovalMode, SignatureType, SignerConfiguration, SigningRequest
# Classes (VI): SignerRole, ApprovalMode, SignatureType, SignerConfiguration, SigningRequest
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/business-licensing-service/app/models/signing_config.py

Purpose (EN):
Signing and approval configuration models for Vietnam business licensing.
Metadata only - no cryptographic implementation.

Purpose (VI):
Mô hình cấu hình ký và phê duyệt cho cấp phép kinh doanh Việt Nam.
Chỉ siêu dữ liệu - không triển khai mã hóa.

ADDITIVE ONLY - Does not modify existing Phase 5/6 logic.
CHỈ BỔ SUNG - Không sửa đổi logic Giai đoạn 5/6 hiện có.
"""

from enum import Enum
from typing import List, Optional
from dataclasses import dataclass
from datetime import datetime


class SignerRole(str, Enum):
    """
    Authorized signer roles in Vietnam government administration.
    Vai trò người ký có thẩm quyền trong quản lý nhà nước Việt Nam.
    """
    
    RESPONSIBLE_OFFICER = "RESPONSIBLE_OFFICER"
    """
    EN: Officer directly responsible for the procedure (e.g., civil servant).
    VI: Cán bộ trực tiếp phụ trách thủ tục (ví dụ: công chức).
    """
    
    SUPERVISOR = "SUPERVISOR"
    """
    EN: Supervisory officer or department head.
    VI: Cán bộ giám sát hoặc trưởng phòng.
    """
    
    DIRECTOR = "DIRECTOR"
    """
    EN: Director of department or higher authority.
    VI: Giám đốc sở hoặc cấp có thẩm quyền cao hơn.
    """


class ApprovalMode(str, Enum):
    """
    Approval modes for signing workflow.
    Chế độ phê duyệt cho quy trình ký.
    
    EN: These modes determine how much automation is applied.
    VI: Các chế độ này xác định mức độ tự động hóa được áp dụng.
    """
    
    MANUAL_SIGN = "MANUAL_SIGN"
    """
    EN: Human must review and sign manually (default for all procedures).
    VI: Con người phải xem xét và ký thủ công (mặc định cho tất cả thủ tục).
    """
    
    AI_PRECHECK_THEN_MANUAL = "AI_PRECHECK_THEN_MANUAL"
    """
    EN: AI performs pre-check, but human must still sign (for low-risk cases).
    VI: AI thực hiện kiểm tra trước, nhưng con người vẫn phải ký (cho trường hợp rủi ro thấp).
    """
    
    AUTO_APPROVE = "AUTO_APPROVE"
    """
    EN: Automatic approval for very low-risk, routine cases (requires legal authorization).
    VI: Phê duyệt tự động cho trường hợp thường lệ, rủi ro rất thấp (cần uỷ quyền hợp pháp).
    WARNING: Use with extreme caution; must be explicitly enabled by regulation.
    CẢNH BÁO: Sử dụng với thận trọng tuyệt đối; phải được quy định cho phép rõ ràng.
    """


class SignatureType(str, Enum):
    """
    Electronic signature types used in Vietnam.
    Loại chữ ký điện tử được sử dụng tại Việt Nam.
    
    EN: These align with Vietnam Law on Electronic Transactions 2005 (amended 2023).
    VI: Các loại này phù hợp với Luật Giao dịch điện tử 2005 (sửa đổi 2023).
    """
    
    USB_TOKEN = "USB_TOKEN"
    """
    EN: USB token-based digital signature (hardware-based).
    VI: Chữ ký số dựa trên USB token (phần cứng).
    """
    
    CLOUD_SIGNATURE = "CLOUD_SIGNATURE"
    """
    EN: Cloud-based digital signature (VNPT, Viettel, FPT providers).
    VI: Chữ ký số trên đám mây (nhà cung cấp VNPT, Viettel, FPT).
    """
    
    INTERNAL_REGISTERED_SIGNATURE = "INTERNAL_REGISTERED_SIGNATURE"
    """
    EN: Internal system registered signature (for internal workflows only).
    VI: Chữ ký đăng ký hệ thống nội bộ (chỉ cho quy trình nội bộ).
    """


@dataclass
class SignerConfiguration:
    """
    Configuration for authorized signer in the system.
    Cấu hình cho người ký có thẩm quyền trong hệ thống.
    
    EN: This model defines who can sign and under what conditions.
    VI: Mô hình này xác định ai có thể ký và trong điều kiện nào.
    """
    
    signer_id: str
    """
    EN: Unique identifier for the signer (officer ID).
    VI: Mã định danh duy nhất cho người ký (ID cán bộ).
    """
    
    signer_name: str
    """
    EN: Full name of the signer.
    VI: Họ và tên đầy đủ của người ký.
    """
    
    role: SignerRole
    """
    EN: Administrative role of the signer.
    VI: Vai trò hành chính của người ký.
    """
    
    approval_mode: ApprovalMode
    """
    EN: Approval mode for this signer.
    VI: Chế độ phê duyệt cho người ký này.
    """
    
    allowed_uc_types: List[str]
    """
    EN: List of use case types this signer can approve (e.g., ["UC01", "UC02"]).
    VI: Danh sách loại thủ tục mà người ký này có thể phê duyệt (ví dụ: ["UC01", "UC02"]).
    """
    
    signature_type: SignatureType
    """
    EN: Type of electronic signature this signer uses.
    VI: Loại chữ ký điện tử mà người ký này sử dụng.
    """
    
    active: bool = True
    """
    EN: Whether this signer is currently active.
    VI: Liệu người ký này hiện đang hoạt động hay không.
    """
    
    department: Optional[str] = None
    """
    EN: Department or division of the signer.
    VI: Phòng ban hoặc bộ phận của người ký.
    """
    
    contact_email: Optional[str] = None
    """
    EN: Contact email for notifications.
    VI: Email liên hệ để gửi thông báo.
    """
    
    max_approvals_per_day: Optional[int] = None
    """
    EN: Maximum number of approvals per day (workload control).
    VI: Số lượng phê duyệt tối đa mỗi ngày (kiểm soát khối lượng công việc).
    """
    
    created_at: Optional[datetime] = None
    """
    EN: When this configuration was created.
    VI: Khi cấu hình này được tạo.
    """
    
    updated_at: Optional[datetime] = None
    """
    EN: When this configuration was last updated.
    VI: Khi cấu hình này được cập nhật lần cuối.
    """
    
    def can_approve_uc(self, uc_code: str) -> bool:
        """
        Check if this signer can approve a specific use case.
        Kiểm tra xem người ký này có thể phê duyệt thủ tục cụ thể hay không.
        
        Args:
            uc_code: Use case code (e.g., "UC01", "UC02")
            
        Returns:
            True if signer can approve this use case, False otherwise.
        """
        if not self.active:
            return False
        return uc_code in self.allowed_uc_types
    
    def to_dict(self) -> dict:
        """
        Convert to dictionary for JSON serialization.
        Chuyển đổi sang từ điển để tuần tự hóa JSON.
        """
        return {
            "signer_id": self.signer_id,
            "signer_name": self.signer_name,
            "role": self.role.value,
            "approval_mode": self.approval_mode.value,
            "allowed_uc_types": self.allowed_uc_types,
            "signature_type": self.signature_type.value,
            "active": self.active,
            "department": self.department,
            "contact_email": self.contact_email,
            "max_approvals_per_day": self.max_approvals_per_day,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


@dataclass
class SigningRequest:
    """
    Metadata for a signing request (no actual signing implementation).
    Siêu dữ liệu cho yêu cầu ký (không triển khai ký thực tế).
    
    EN: This represents a request for authorized signature on approved documents.
    VI: Đây đại diện cho yêu cầu chữ ký có thẩm quyền trên tài liệu đã phê duyệt.
    """
    
    request_id: str
    """
    EN: Unique identifier for the signing request.
    VI: Mã định danh duy nhất cho yêu cầu ký.
    """
    
    procedure_id: str
    """
    EN: Associated procedure ID.
    VI: ID thủ tục liên quan.
    """
    
    procedure_code: str
    """
    EN: Procedure code (e.g., "REGISTRATION", "AMENDMENT").
    VI: Mã thủ tục (ví dụ: "REGISTRATION", "AMENDMENT").
    """
    
    assigned_signer_id: str
    """
    EN: Signer assigned to this request.
    VI: Người ký được chỉ định cho yêu cầu này.
    """
    
    status: str
    """
    EN: Signing request status (PENDING, SIGNED, REJECTED).
    VI: Trạng thái yêu cầu ký (PENDING, SIGNED, REJECTED).
    """
    
    created_at: datetime
    """
    EN: When the signing request was created.
    VI: Khi yêu cầu ký được tạo.
    """
    
    due_at: Optional[datetime] = None
    """
    EN: Deadline for signing (SLA).
    VI: Hạn chót để ký (SLA).
    """
    
    signed_at: Optional[datetime] = None
    """
    EN: When the document was signed (if completed).
    VI: Khi tài liệu được ký (nếu hoàn thành).
    """
    
    rejection_reason: Optional[str] = None
    """
    EN: Reason for rejection (if signer rejects).
    VI: Lý do từ chối (nếu người ký từ chối).
    """
    
    def to_dict(self) -> dict:
        """
        Convert to dictionary for JSON serialization.
        Chuyển đổi sang từ điển để tuần tự hóa JSON.
        """
        return {
            "request_id": self.request_id,
            "procedure_id": self.procedure_id,
            "procedure_code": self.procedure_code,
            "assigned_signer_id": self.assigned_signer_id,
            "status": self.status,
            "created_at": self.created_at.isoformat(),
            "due_at": self.due_at.isoformat() if self.due_at else None,
            "signed_at": self.signed_at.isoformat() if self.signed_at else None,
            "rejection_reason": self.rejection_reason,
        }