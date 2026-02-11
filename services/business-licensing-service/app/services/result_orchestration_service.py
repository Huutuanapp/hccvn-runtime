# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/result_orchestration_service.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): logging, typing, datetime, uuid, app.models.result_status, app.models.signing_config, app.services.email_notification_service
# Imports (VI): logging, typing, datetime, uuid, app.models.result_status, app.models.signing_config, app.services.email_notification_service
# Functions (EN): get_result_orchestration_service
# Functions (VI): get_result_orchestration_service
# Classes (EN): ResultOrchestrationService
# Classes (VI): ResultOrchestrationService
# Variables (EN): logger, _orchestration_service
# Variables (VI): logger, _orchestration_service
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/business-licensing-service/app/services/result_orchestration_service.py

Purpose (EN):
Orchestration service for Vietnam business licensing result classification,
email notification, and signing flow preparation. This service bridges HITL
decisions to real-world administrative outcomes WITHOUT modifying core logic.

Purpose (VI):
Dịch vụ điều phối cho phân loại kết quả cấp phép kinh doanh Việt Nam,
thông báo email và chuẩn bị quy trình ký. Dịch vụ này kết nối quyết định HITL
với kết quả hành chính thực tế MÀ KHÔNG sửa đổi logic lõi.

ADDITIVE ONLY - Does not modify existing Phase 5/6 logic.
CHỈ BỔ SUNG - Không sửa đổi logic Giai đoạn 5/6 hiện có.
"""

import logging
from typing import Optional, List
from datetime import datetime, timedelta
from uuid import uuid4

from app.models.result_status import (
    ResultStatus,
    ResultSummary,
    DeficiencyItem,
    DeficiencyCategory,
    COMMON_DEFICIENCIES,
)
from app.models.signing_config import (
    SigningRequest,
    SignerConfiguration,
    ApprovalMode,
)
from app.services.email_notification_service import get_email_notification_service

logger = logging.getLogger(__name__)


class ResultOrchestrationService:
    """
    Orchestration service for post-HITL result classification and workflows.
    Dịch vụ điều phối cho phân loại kết quả sau HITL và quy trình.
    
    EN: This service integrates result classification, email notification,
        and signing flow preparation without touching core decision logic.
    VI: Dịch vụ này tích hợp phân loại kết quả, thông báo email và chuẩn bị
        quy trình ký mà không chạm vào logic quyết định lõi.
    """
    
    def __init__(self):
        """
        Initialize orchestration service.
        Khởi tạo dịch vụ điều phối.
        """
        self.email_service = get_email_notification_service()
    
    def process_hitl_decision(
        self,
        procedure_id: str,
        procedure_code: str,
        decision_action: str,
        decision_reason: str,
        decided_by: str,
        decided_by_role: str,
        applicant_name: str,
        applicant_email: str,
        representative_name: Optional[str] = None,
        authorized_rep_email: Optional[str] = None,
    ) -> ResultSummary:
        """
        Process HITL decision and classify into Vietnam result status.
        Xử lý quyết định HITL và phân loại thành trạng thái kết quả Việt Nam.
        
        EN: This method is called AFTER HITL decision is recorded (Phase 6).
            It does NOT modify the decision itself, only adds orchestration.
        VI: Phương thức này được gọi SAU KHI quyết định HITL được ghi lại (Giai đoạn 6).
            Nó KHÔNG sửa đổi quyết định, chỉ thêm điều phối.
        
        Args:
            procedure_id: Unique procedure identifier
            procedure_code: Procedure code (e.g., "REGISTRATION", "AMENDMENT")
            decision_action: Decision action from Phase 6 (AUTO, WARN, ESCALATE)
            decision_reason: Human-provided decision reason
            decided_by: Officer who made the decision
            decided_by_role: Role of officer (REVIEWER, SUPERVISOR)
            applicant_name: Name of applicant
            applicant_email: Email of applicant
            representative_name: Name of representative (optional)
            authorized_rep_email: Email of authorized representative (optional)
            
        Returns:
            ResultSummary with Vietnam-specific result status and deficiencies.
        """
        logger.info(
            f"[ORCHESTRATION] Processing HITL decision for procedure {procedure_id} "
            f"with action {decision_action}"
        )
        
        # EN: Classify result based on decision action and reason
        # VI: Phân loại kết quả dựa trên hành động quyết định và lý do
        result_status, deficiencies = self._classify_result(
            decision_action=decision_action,
            decision_reason=decision_reason,
            procedure_code=procedure_code,
        )
        
        # EN: Build result summary
        # VI: Xây dựng tóm tắt kết quả
        result_summary = ResultSummary(
            result_status=result_status,
            deficiencies=deficiencies,
            legal_notes=self._get_legal_notes(result_status, procedure_code),
            deadline_for_response=(
                datetime.now() + timedelta(days=15)
                if result_status == ResultStatus.REQUEST_ADDITIONAL_DOCUMENTS
                else None
            ),
            decided_by=decided_by,
            decided_at=datetime.now(),
        )
        
        # EN: Send email notification (NON-BLOCKING)
        # VI: Gửi thông báo email (KHÔNG CHẶN)
        try:
            self.email_service.send_result_notification(
                result_summary=result_summary,
                procedure_id=procedure_id,
                procedure_type=self._get_procedure_type_display(procedure_code),
                applicant_name=applicant_name,
                applicant_email=applicant_email,
                representative_name=representative_name,
                authorized_rep_email=authorized_rep_email,
                submission_date=datetime.now(),
            )
        except Exception as e:
            # EN: Email failure is logged but does NOT break the flow
            # VI: Lỗi email được ghi log nhưng KHÔNG làm hỏng quy trình
            logger.error(
                f"[ORCHESTRATION] Email notification failed for {procedure_id}: {e}",
                exc_info=True,
            )
        
        # EN: Prepare signing request if APPROVED
        # VI: Chuẩn bị yêu cầu ký nếu APPROVED
        if result_status == ResultStatus.APPROVED_PENDING_SIGNATURE:
            try:
                self._prepare_signing_request(
                    procedure_id=procedure_id,
                    procedure_code=procedure_code,
                    decided_by_role=decided_by_role,
                )
            except Exception as e:
                # EN: Signing preparation failure is logged but does NOT break the flow
                # VI: Lỗi chuẩn bị ký được ghi log nhưng KHÔNG làm hỏng quy trình
                logger.error(
                    f"[ORCHESTRATION] Signing request preparation failed for {procedure_id}: {e}",
                    exc_info=True,
                )
        
        logger.info(
            f"[ORCHESTRATION] Completed processing for {procedure_id}: {result_status.value}"
        )
        
        return result_summary
    
    def _classify_result(
        self,
        decision_action: str,
        decision_reason: str,
        procedure_code: str,
    ) -> tuple[ResultStatus, List[DeficiencyItem]]:
        """
        Classify result status and deficiencies based on HITL decision.
        Phân loại trạng thái kết quả và thiếu sót dựa trên quyết định HITL.
        
        EN: This is a simple mapping logic. In production, this could be
            enhanced with ML models or rule-based expert systems.
        VI: Đây là logic ánh xạ đơn giản. Trong sản xuất, có thể được tăng cường
            bằng mô hình ML hoặc hệ thống chuyên gia dựa trên quy tắc.
        
        Args:
            decision_action: AUTO, WARN, or ESCALATE
            decision_reason: Human-provided reason
            procedure_code: Procedure code
            
        Returns:
            Tuple of (ResultStatus, List[DeficiencyItem])
        """
        # EN: Parse decision reason to detect deficiencies (simple keyword matching)
        # VI: Phân tích lý do quyết định để phát hiện thiếu sót (khớp từ khóa đơn giản)
        reason_lower = decision_reason.lower()
        detected_deficiencies = []
        
        # EN: Keyword detection for common deficiencies (Vietnam reality)
        # VI: Phát hiện từ khóa cho thiếu sót phổ biến (thực tế Việt Nam)
        if any(keyword in reason_lower for keyword in ["cccd", "căn cước", "identity", "id"]):
            detected_deficiencies.append(COMMON_DEFICIENCIES["ID_MISSING_CCCD"])
        
        if any(keyword in reason_lower for keyword in ["ủy quyền", "power of attorney", "poa"]):
            detected_deficiencies.append(COMMON_DEFICIENCIES["AUTH_INVALID_POA"])
        
        if any(keyword in reason_lower for keyword in ["điều lệ", "charter"]):
            detected_deficiencies.append(COMMON_DEFICIENCIES["LEGAL_MISSING_CHARTER"])
        
        if any(keyword in reason_lower for keyword in ["ngành nghề", "business line", "conditional"]):
            detected_deficiencies.append(COMMON_DEFICIENCIES["BUSINESS_CONDITIONAL_CERT"])
        
        if any(keyword in reason_lower for keyword in ["vốn", "capital", "góp vốn"]):
            detected_deficiencies.append(COMMON_DEFICIENCIES["CAPITAL_INSUFFICIENT_PROOF"])
        
        if any(keyword in reason_lower for keyword in ["địa chỉ", "address", "trụ sở"]):
            detected_deficiencies.append(COMMON_DEFICIENCIES["ADDRESS_NO_PROOF"])
        
        if any(keyword in reason_lower for keyword in ["chữ ký", "signature", "đóng dấu"]):
            detected_deficiencies.append(COMMON_DEFICIENCIES["OTHER_MISSING_SIGNATURE"])
        
        # EN: Determine result status based on action and detected deficiencies
        # VI: Xác định trạng thái kết quả dựa trên hành động và thiếu sót phát hiện
        if decision_action == "AUTO":
            # EN: AUTO means fully approved (no deficiencies)
            # VI: AUTO có nghĩa là được phê duyệt đầy đủ (không có thiếu sót)
            return ResultStatus.APPROVED_PENDING_SIGNATURE, []
        
        elif decision_action == "WARN":
            # EN: WARN with deficiencies → REQUEST_ADDITIONAL
            # VI: WARN với thiếu sót → REQUEST_ADDITIONAL
            if detected_deficiencies:
                return ResultStatus.REQUEST_ADDITIONAL_DOCUMENTS, detected_deficiencies
            else:
                # EN: WARN without specific deficiencies → APPROVED (minor issues resolved)
                # VI: WARN không có thiếu sót cụ thể → APPROVED (vấn đề nhỏ đã giải quyết)
                return ResultStatus.APPROVED_PENDING_SIGNATURE, []
        
        else:  # ESCALATE
            # EN: ESCALATE can be either REQUEST_ADDITIONAL or REJECTED
            # VI: ESCALATE có thể là REQUEST_ADDITIONAL hoặc REJECTED
            if detected_deficiencies:
                # EN: Check if any violation keywords indicate rejection
                # VI: Kiểm tra xem có từ khóa vi phạm nào chỉ ra từ chối không
                rejection_keywords = [
                    "từ chối", "reject", "vi phạm", "violation", "không đủ điều kiện",
                    "ineligible", "bất hợp pháp", "illegal"
                ]
                if any(keyword in reason_lower for keyword in rejection_keywords):
                    return ResultStatus.REJECTED, detected_deficiencies
                else:
                    return ResultStatus.REQUEST_ADDITIONAL_DOCUMENTS, detected_deficiencies
            else:
                # EN: ESCALATE without deficiencies → likely rejection (no specific reason)
                # VI: ESCALATE không có thiếu sót → có khả năng từ chối (không có lý do cụ thể)
                return ResultStatus.REJECTED, []
    
    def _get_legal_notes(self, result_status: ResultStatus, procedure_code: str) -> str:
        """
        Get legal notes for result status (Vietnam context).
        Lấy ghi chú pháp lý cho trạng thái kết quả (bối cảnh Việt Nam).
        """
        if result_status == ResultStatus.APPROVED_PENDING_SIGNATURE:
            return (
                "Căn cứ Luật Doanh nghiệp 2020, hồ sơ đã được phê duyệt và sẽ được cấp "
                "Giấy chứng nhận đăng ký doanh nghiệp sau khi ký. / "
                "Based on Enterprise Law 2020, the application has been approved and "
                "the business registration certificate will be issued after signature."
            )
        elif result_status == ResultStatus.REQUEST_ADDITIONAL_DOCUMENTS:
            return (
                "Căn cứ Luật Doanh nghiệp 2020, Điều 30, hồ sơ còn thiếu sót và cần bổ sung. "
                "Vui lòng nộp đầy đủ trong thời hạn quy định. / "
                "Based on Enterprise Law 2020, Article 30, the application has deficiencies "
                "and requires additional documents. Please submit within the prescribed deadline."
            )
        else:  # REJECTED
            return (
                "Căn cứ Luật Doanh nghiệp 2020, hồ sơ không đáp ứng điều kiện cấp phép. "
                "Quý vị có quyền khiếu nại theo quy định. / "
                "Based on Enterprise Law 2020, the application does not meet licensing conditions. "
                "You have the right to file a complaint as prescribed."
            )
    
    def _get_procedure_type_display(self, procedure_code: str) -> str:
        """
        Get display name for procedure type (Vietnamese).
        Lấy tên hiển thị cho loại thủ tục (tiếng Việt).
        """
        mapping = {
            "REGISTRATION": "Đăng ký doanh nghiệp",
            "AMENDMENT": "Thay đổi đăng ký doanh nghiệp",
            "TERMINATION": "Giải thể doanh nghiệp",
            "AUTHORIZATION": "Ủy quyền đại diện pháp luật",
        }
        return mapping.get(procedure_code, procedure_code)
    
    def _prepare_signing_request(
        self,
        procedure_id: str,
        procedure_code: str,
        decided_by_role: str,
    ) -> SigningRequest:
        """
        Prepare signing request metadata (no actual signing implementation).
        Chuẩn bị siêu dữ liệu yêu cầu ký (không triển khai ký thực tế).
        
        EN: This creates a signing request record for manual signing workflow.
            In production, this would be stored in a database and routed to
            authorized signers.
        VI: Tạo bản ghi yêu cầu ký cho quy trình ký thủ công.
            Trong sản xuất, sẽ được lưu trong cơ sở dữ liệu và chuyển đến
            người ký có thẩm quyền.
        
        Args:
            procedure_id: Unique procedure identifier
            procedure_code: Procedure code
            decided_by_role: Role of officer who made HITL decision
            
        Returns:
            SigningRequest metadata object.
        """
        # EN: Assign signer based on procedure code (simple assignment logic)
        # VI: Chỉ định người ký dựa trên mã thủ tục (logic chỉ định đơn giản)
        # TODO: In production, query actual signer configuration from database
        assigned_signer_id = self._assign_signer(procedure_code, decided_by_role)
        
        signing_request = SigningRequest(
            request_id=str(uuid4()),
            procedure_id=procedure_id,
            procedure_code=procedure_code,
            assigned_signer_id=assigned_signer_id,
            status="PENDING",
            created_at=datetime.now(),
            due_at=datetime.now() + timedelta(hours=48),  # 48 hours SLA
        )
        
        logger.info(
            f"[ORCHESTRATION] Created signing request {signing_request.request_id} "
            f"for procedure {procedure_id}, assigned to {assigned_signer_id}"
        )
        
        # TODO: Store signing request in database
        # Example:
        # signing_request_repo.create(signing_request)
        
        return signing_request
    
    def _assign_signer(self, procedure_code: str, decided_by_role: str) -> str:
        """
        Assign signer based on procedure code and decider role.
        Chỉ định người ký dựa trên mã thủ tục và vai trò người quyết định.
        
        EN: This is a simplified assignment logic. In production, this would
            query signer configuration from database and apply workload balancing.
        VI: Đây là logic chỉ định đơn giản. Trong sản xuất, sẽ truy vấn cấu hình
            người ký từ cơ sở dữ liệu và áp dụng cân bằng khối lượng công việc.
        """
        # EN: Simple assignment: if HITL decider is SUPERVISOR, assign to DIRECTOR
        # VI: Chỉ định đơn giản: nếu người quyết định HITL là SUPERVISOR, chỉ định cho DIRECTOR
        if decided_by_role == "SUPERVISOR":
            return "DIRECTOR_001"
        else:
            return "SUPERVISOR_001"


# EN: Global orchestration service singleton
# VI: Singleton dịch vụ điều phối toàn cục
_orchestration_service: Optional[ResultOrchestrationService] = None


def get_result_orchestration_service() -> ResultOrchestrationService:
    """
    Get global result orchestration service singleton.
    Lấy singleton dịch vụ điều phối kết quả toàn cục.
    """
    global _orchestration_service
    if _orchestration_service is None:
        _orchestration_service = ResultOrchestrationService()
    return _orchestration_service