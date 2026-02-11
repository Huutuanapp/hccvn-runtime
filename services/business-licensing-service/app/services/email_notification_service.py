# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/email_notification_service.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): logging, pathlib, typing, datetime, app.models.result_status
# Imports (VI): logging, pathlib, typing, datetime, app.models.result_status
# Functions (EN): get_email_notification_service
# Functions (VI): get_email_notification_service
# Classes (EN): EmailNotificationService
# Classes (VI): EmailNotificationService
# Variables (EN): logger, _email_service
# Variables (VI): logger, _email_service
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/business-licensing-service/app/services/email_notification_service.py

Purpose (EN):
Non-blocking email notification service for Vietnam business licensing procedures.
Sends official notifications to applicants based on result status.

Purpose (VI):
Dịch vụ thông báo email không chặn cho thủ tục cấp phép kinh doanh Việt Nam.
Gửi thông báo chính thức cho người đăng ký dựa trên trạng thái kết quả.

ADDITIVE ONLY - Does not modify existing Phase 5/6 logic.
CHỈ BỔ SUNG - Không sửa đổi logic Giai đoạn 5/6 hiện có.
"""

import logging
from pathlib import Path
from typing import Optional, List
from datetime import datetime

from app.models.result_status import ResultStatus, ResultSummary, DeficiencyItem

logger = logging.getLogger(__name__)


class EmailNotificationService:
    """
    Service for sending email notifications to applicants.
    Dịch vụ gửi thông báo email cho người đăng ký.
    
    EN: This service is NON-BLOCKING - email failures do NOT break the system.
    VI: Dịch vụ này KHÔNG CHẶN - lỗi email KHÔNG làm hỏng hệ thống.
    """
    
    TEMPLATE_DIR = Path(__file__).parent.parent / "templates" / "email"
    
    def __init__(self):
        """
        Initialize email notification service.
        Khởi tạo dịch vụ thông báo email.
        """
        self.template_dir = self.TEMPLATE_DIR
        
    def send_result_notification(
        self,
        result_summary: ResultSummary,
        procedure_id: str,
        procedure_type: str,
        applicant_name: str,
        applicant_email: str,
        representative_name: Optional[str] = None,
        authorized_rep_email: Optional[str] = None,
        submission_date: Optional[datetime] = None,
    ) -> bool:
        """
        Send result notification email based on result status.
        Gửi email thông báo kết quả dựa trên trạng thái kết quả.
        
        Args:
            result_summary: Result summary with status and deficiencies
            procedure_id: Unique procedure identifier
            procedure_type: Type of procedure (e.g., "Đăng ký doanh nghiệp")
            applicant_name: Name of applicant
            applicant_email: Email of applicant
            representative_name: Name of representative (if power of attorney)
            authorized_rep_email: Email of authorized representative (optional)
            submission_date: Date application was submitted
            
        Returns:
            True if email sent successfully, False otherwise (non-blocking).
        """
        try:
            # EN: Determine which template to use
            # VI: Xác định mẫu email nào sẽ sử dụng
            if result_summary.result_status == ResultStatus.APPROVED_PENDING_SIGNATURE:
                template_file = "approved_pending_signature.txt"
            elif result_summary.result_status == ResultStatus.REQUEST_ADDITIONAL_DOCUMENTS:
                template_file = "request_additional_documents.txt"
            elif result_summary.result_status == ResultStatus.REJECTED:
                template_file = "rejected.txt"
            else:
                logger.error(f"Unknown result status: {result_summary.result_status}")
                return False
            
            # EN: Load email template
            # VI: Tải mẫu email
            template_path = self.template_dir / template_file
            if not template_path.exists():
                logger.error(f"Email template not found: {template_path}")
                return False
            
            with open(template_path, "r", encoding="utf-8") as f:
                email_body = f.read()
            
            # EN: Prepare template variables
            # VI: Chuẩn bị biến cho mẫu
            variables = {
                "procedure_id": procedure_id,
                "procedure_type": procedure_type,
                "applicant_name": applicant_name,
                "representative_name": representative_name or applicant_name,
                "submission_date": (
                    submission_date.strftime("%d/%m/%Y") 
                    if submission_date else datetime.now().strftime("%d/%m/%Y")
                ),
                "legal_notes": result_summary.legal_notes or "Không có ghi chú bổ sung. / No additional notes.",
                "notification_date": datetime.now().strftime("%d/%m/%Y"),
            }
            
            # EN: Add deficiency list if applicable
            # VI: Thêm danh sách thiếu sót nếu có
            if result_summary.deficiencies:
                deficiency_list = self._format_deficiency_list(result_summary.deficiencies)
                variables["deficiency_list"] = deficiency_list
            else:
                variables["deficiency_list"] = ""
            
            # EN: Add deadline if REQUEST_ADDITIONAL
            # VI: Thêm hạn chót nếu REQUEST_ADDITIONAL
            if result_summary.deadline_for_response:
                variables["deadline_for_response"] = result_summary.deadline_for_response.strftime("%d/%m/%Y %H:%M")
            else:
                variables["deadline_for_response"] = "Không áp dụng / Not applicable"
            
            # EN: Add expected completion date for APPROVED
            # VI: Thêm ngày dự kiến hoàn thành cho APPROVED
            if result_summary.result_status == ResultStatus.APPROVED_PENDING_SIGNATURE:
                # EN: Estimate 2 business days for signature
                # VI: Ước tính 2 ngày làm việc để ký
                from datetime import timedelta
                expected_date = datetime.now() + timedelta(days=2)
                variables["expected_completion_date"] = expected_date.strftime("%d/%m/%Y")
            
            # EN: Replace variables in template
            # VI: Thay thế biến trong mẫu
            for key, value in variables.items():
                placeholder = "{" + key + "}"
                email_body = email_body.replace(placeholder, str(value))
            
            # EN: Determine subject line
            # VI: Xác định tiêu đề email
            if result_summary.result_status == ResultStatus.APPROVED_PENDING_SIGNATURE:
                subject = f"✅ Phê duyệt hồ sơ #{procedure_id} - {procedure_type}"
            elif result_summary.result_status == ResultStatus.REQUEST_ADDITIONAL_DOCUMENTS:
                subject = f"⚠️ Yêu cầu bổ sung hồ sơ #{procedure_id} - {procedure_type}"
            else:  # REJECTED
                subject = f"❌ Từ chối hồ sơ #{procedure_id} - {procedure_type}"
            
            # EN: Determine recipients
            # VI: Xác định người nhận
            recipients = [applicant_email]
            if authorized_rep_email and authorized_rep_email != applicant_email:
                recipients.append(authorized_rep_email)
            
            # EN: Send email (mock implementation - integrate with actual email service)
            # VI: Gửi email (triển khai giả - tích hợp với dịch vụ email thực)
            logger.info(
                f"[EMAIL NOTIFICATION] Sending email to {recipients} "
                f"for procedure {procedure_id} with status {result_summary.result_status.value}"
            )
            
            # EN: TODO: Integrate with actual email service (SMTP, SendGrid, AWS SES, etc.)
            # VI: TODO: Tích hợp với dịch vụ email thực (SMTP, SendGrid, AWS SES, v.v.)
            # Example integration point:
            # email_client.send(
            #     to=recipients,
            #     subject=subject,
            #     body=email_body,
            #     from_email="noreply@hccvn.gov.vn",
            # )
            
            return True
            
        except Exception as e:
            # EN: Email failure is NON-BLOCKING - log error but do not raise
            # VI: Lỗi email là KHÔNG CHẶN - ghi log lỗi nhưng không ném ngoại lệ
            logger.error(
                f"Failed to send email notification for procedure {procedure_id}: {e}",
                exc_info=True,
            )
            return False
    
    def _format_deficiency_list(self, deficiencies: List[DeficiencyItem]) -> str:
        """
        Format deficiency list for email template (Vietnamese + English).
        Định dạng danh sách thiếu sót cho mẫu email (Tiếng Việt + Tiếng Anh).
        
        Args:
            deficiencies: List of deficiency items
            
        Returns:
            Formatted deficiency list string.
        """
        lines = []
        
        for i, deficiency in enumerate(deficiencies, start=1):
            # EN: Vietnamese section
            # VI: Phần tiếng Việt
            lines.append(f"{i}. {deficiency.description_vi}")
            lines.append(f"   Danh mục: {deficiency.category.value}")
            lines.append(f"   Căn cứ pháp lý: {deficiency.legal_basis}")
            lines.append(f"   Hướng dẫn: {deficiency.instruction_vi}")
            lines.append(f"   Bắt buộc: {'Có' if deficiency.required else 'Không'}")
            lines.append("")
            
            # EN: English section
            # VI: Phần tiếng Anh
            lines.append(f"   EN: {deficiency.description_en}")
            lines.append(f"   Category: {deficiency.category.value}")
            lines.append(f"   Legal Basis: {deficiency.legal_basis}")
            lines.append(f"   Required: {'Yes' if deficiency.required else 'No'}")
            lines.append("")
            lines.append("─" * 60)
            lines.append("")
        
        return "\n".join(lines)


# EN: Global email notification service singleton
# VI: Singleton dịch vụ thông báo email toàn cục
_email_service: Optional[EmailNotificationService] = None


def get_email_notification_service() -> EmailNotificationService:
    """
    Get global email notification service singleton.
    Lấy singleton dịch vụ thông báo email toàn cục.
    """
    global _email_service
    if _email_service is None:
        _email_service = EmailNotificationService()
    return _email_service