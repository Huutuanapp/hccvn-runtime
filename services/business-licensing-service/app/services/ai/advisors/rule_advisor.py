# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/ai/advisors/rule_advisor.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, logging, app.services.ai.advisors.base_advisor
# Imports (VI): typing, logging, app.services.ai.advisors.base_advisor
# Functions (EN): get_rule_advisor, reset_rule_advisor
# Functions (VI): get_rule_advisor, reset_rule_advisor
# Classes (EN): RuleAdvisor
# Classes (VI): RuleAdvisor
# Variables (EN): logger, _global_rule_advisor
# Variables (VI): logger, _global_rule_advisor
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/services/ai/advisors/rule_advisor.py
Purpose: Deterministic Rule-Based Advisor
EN: Provides rule-based advisory guidance for WARN/ESCALATE decisions
VI: Cung cấp hướng dẫn tư vấn dựa trên quy tắc cho quyết định WARN/ESCALATE

PHASE 5.4 - AI ADVISOR (NON-OVERRIDING):
- Deterministic advisor (default ON)
- Advisory output only - never overrides decisions
- Rule-based recommendations for human review
"""

from typing import Dict, Any, List
import logging

from app.services.ai.advisors.base_advisor import (
    BaseAdvisor,
    AdvisoryOutput,
    AdvisorySeverity,
)

logger = logging.getLogger(__name__)


# ============================================================================
# RULE-BASED ADVISOR
# ============================================================================

class RuleAdvisor(BaseAdvisor):
    """
    Deterministic rule-based advisor for WARN/ESCALATE decisions.
    
    EN: Provides structured recommendations based on decision characteristics.
        Uses deterministic rules - no LLM, no randomness.
    VI: Cung cấp đề xuất có cấu trúc dựa trên đặc điểm quyết định.
        Sử dụng quy tắc xác định - không LLM, không ngẫu nhiên.
    
    ADVISORY RULES:
    ---------------
    1. ESCALATE (confidence < 0.70) → CRITICAL severity
       - Recommend manual review by legal expert
       - Suggest validation checks
       - Provide relevant regulations
    
    2. WARN (confidence 0.70-0.89) → CAUTION severity
       - Recommend human verification
       - Suggest additional data collection
       - Flag potential edge cases
    
    DESIGN PRINCIPLES:
    ------------------
    - Deterministic: Same input always produces same output
    - Non-overriding: Advisory only, never modifies decision
    - Type-safe: Full type hints throughout
    - Bilingual: EN/VI comments
    """
    
    def __init__(self, enabled: bool = True):
        """
        Initialize RuleAdvisor.
        
        Args:
            enabled: Whether advisor is enabled (default: True)
        """
        super().__init__(advisor_name="RuleAdvisor", enabled=enabled)
    
    def provide_advice(
        self,
        uc_type: str,
        confidence_score: float,
        confidence_band: str,
        decision_action: str,
        detected_fields: Dict[str, Any],
        reasons: List[str],
    ) -> AdvisoryOutput:
        """
        Provide rule-based advisory guidance.
        
        EN: Generates structured recommendations based on decision characteristics.
        VI: Tạo đề xuất có cấu trúc dựa trên đặc điểm quyết định.
        
        Args:
            uc_type: Selected Use Case
            confidence_score: Confidence level (0.0-1.0)
            confidence_band: HIGH / MEDIUM / LOW
            decision_action: AUTO / WARN / ESCALATE
            detected_fields: Fields influencing decision
            reasons: Decision factors
        
        Returns:
            AdvisoryOutput: Advisory guidance for human review
        """
        
        # Determine severity based on action
        if decision_action == "ESCALATE":
            severity = AdvisorySeverity.CRITICAL
        elif decision_action == "WARN":
            severity = AdvisorySeverity.CAUTION
        else:
            severity = AdvisorySeverity.INFO
        
        # Generate recommendations based on action and UC type
        recommendations = self._generate_recommendations(
            uc_type, confidence_score, decision_action, detected_fields
        )
        
        # Generate warnings based on detected issues
        warnings = self._generate_warnings(
            uc_type, confidence_score, confidence_band, detected_fields, reasons
        )
        
        # Generate confidence note
        confidence_note = self._generate_confidence_note(
            confidence_score, confidence_band, decision_action
        )
        
        # Generate suggested validation checks
        suggested_checks = self._generate_validation_checks(
            uc_type, decision_action, detected_fields
        )
        
        # Generate relevant regulations
        relevant_regulations = self._get_relevant_regulations(uc_type)
        
        # Build context
        context = {
            "uc_type": uc_type,
            "confidence_score": confidence_score,
            "confidence_band": confidence_band,
            "decision_action": decision_action,
            "detected_field_count": len(detected_fields),
            "reason_count": len(reasons),
        }
        
        return AdvisoryOutput(
            advisor_type="RULE",
            severity=severity,
            recommendations=recommendations,
            warnings=warnings,
            context=context,
            confidence_note=confidence_note,
            suggested_checks=suggested_checks,
            relevant_regulations=relevant_regulations,
        )
    
    def _generate_recommendations(
        self,
        uc_type: str,
        confidence_score: float,
        decision_action: str,
        detected_fields: Dict[str, Any],
    ) -> List[str]:
        """
        Generate actionable recommendations based on decision.
        
        EN: Provides specific steps for human reviewer.
        VI: Cung cấp các bước cụ thể cho người đánh giá.
        """
        recommendations = []
        
        if decision_action == "ESCALATE":
            # Critical - requires immediate manual review
            recommendations.append(
                "EN: Escalate to legal expert for manual review | "
                "VI: Chuyển lên chuyên gia pháp lý để xem xét thủ công"
            )
            recommendations.append(
                f"EN: Verify all required documents for {uc_type} | "
                f"VI: Xác minh tất cả tài liệu bắt buộc cho {uc_type}"
            )
            
            # Low confidence - suggest additional data collection
            if confidence_score < 0.50:
                recommendations.append(
                    "EN: Request additional supporting documents from applicant | "
                    "VI: Yêu cầu tài liệu hỗ trợ bổ sung từ người nộp đơn"
                )
        
        elif decision_action == "WARN":
            # Medium confidence - recommend verification
            recommendations.append(
                "EN: Human verification recommended before proceeding | "
                "VI: Khuyến nghị xác minh thủ công trước khi tiếp tục"
            )
            recommendations.append(
                f"EN: Double-check detected fields for {uc_type} accuracy | "
                f"VI: Kiểm tra kỹ các trường phát hiện cho độ chính xác {uc_type}"
            )
        
        # UC-specific recommendations
        if uc_type == "UC-01":
            recommendations.append(
                "EN: Verify business name uniqueness in registry | "
                "VI: Xác minh tính duy nhất của tên doanh nghiệp trong đăng ký"
            )
        elif uc_type == "UC-02":
            recommendations.append(
                "EN: Confirm amendment fields match legal requirements | "
                "VI: Xác nhận các trường sửa đổi phù hợp với yêu cầu pháp lý"
            )
        elif uc_type == "UC-03":
            recommendations.append(
                "EN: Verify termination reason complies with regulations | "
                "VI: Xác minh lý do chấm dứt tuân thủ quy định"
            )
        elif uc_type == "UC-04":
            recommendations.append(
                "EN: Validate authorization scope and legal representative credentials | "
                "VI: Xác thực phạm vi ủy quyền và thông tin đại diện pháp lý"
            )
        elif uc_type == "UC-05":
            recommendations.append(
                "EN: Check business line changes against license conditions | "
                "VI: Kiểm tra thay đổi ngành nghề so với điều kiện giấy phép"
            )
        
        return recommendations
    
    def _generate_warnings(
        self,
        uc_type: str,
        confidence_score: float,
        confidence_band: str,
        detected_fields: Dict[str, Any],
        reasons: List[str],
    ) -> List[str]:
        """
        Generate warnings about potential issues.
        
        EN: Flags concerns for human attention.
        VI: Đánh dấu các mối quan tâm để chú ý thủ công.
        """
        warnings = []
        
        # Low confidence warning
        if confidence_band == "LOW":
            warnings.append(
                f"EN: Low confidence ({confidence_score:.2f}) - UC detection may be ambiguous | "
                f"VI: Tin cậy thấp ({confidence_score:.2f}) - Phát hiện UC có thể mơ hồ"
            )
        
        # Medium confidence warning
        if confidence_band == "MEDIUM":
            warnings.append(
                f"EN: Medium confidence ({confidence_score:.2f}) - Additional verification recommended | "
                f"VI: Tin cậy trung bình ({confidence_score:.2f}) - Khuyến nghị xác minh bổ sung"
            )
        
        # Missing key fields warning
        if not detected_fields or len(detected_fields) < 2:
            warnings.append(
                "EN: Few detected fields - request may be incomplete | "
                "VI: Ít trường được phát hiện - yêu cầu có thể không đầy đủ"
            )
        
        # Ambiguous signals warning
        if len(reasons) > 5:
            warnings.append(
                "EN: Multiple decision factors detected - may indicate edge case | "
                "VI: Nhiều yếu tố quyết định được phát hiện - có thể là trường hợp biên"
            )
        
        return warnings
    
    def _generate_confidence_note(
        self,
        confidence_score: float,
        confidence_band: str,
        decision_action: str,
    ) -> str:
        """
        Generate explanation of confidence level.
        
        EN: Explains why confidence is low/medium.
        VI: Giải thích tại sao tin cậy thấp/trung bình.
        """
        if confidence_band == "LOW":
            return (
                f"EN: Confidence {confidence_score:.2f} is below 0.70 threshold, "
                f"indicating ambiguous UC detection. Manual review required. | "
                f"VI: Tin cậy {confidence_score:.2f} dưới ngưỡng 0.70, "
                f"cho thấy phát hiện UC mơ hồ. Cần xem xét thủ công."
            )
        elif confidence_band == "MEDIUM":
            return (
                f"EN: Confidence {confidence_score:.2f} is between 0.70-0.89, "
                f"suggesting moderate certainty. Human verification recommended. | "
                f"VI: Tin cậy {confidence_score:.2f} nằm giữa 0.70-0.89, "
                f"cho thấy độ chắc chắn trung bình. Khuyến nghị xác minh thủ công."
            )
        else:
            return (
                f"EN: Confidence {confidence_score:.2f} is high (≥0.90), "
                f"indicating strong UC detection. | "
                f"VI: Tin cậy {confidence_score:.2f} cao (≥0.90), "
                f"cho thấy phát hiện UC mạnh."
            )
    
    def _generate_validation_checks(
        self,
        uc_type: str,
        decision_action: str,
        detected_fields: Dict[str, Any],
    ) -> List[str]:
        """
        Generate suggested validation checks.
        
        EN: Specific checks for human reviewer to perform.
        VI: Các kiểm tra cụ thể cho người đánh giá thực hiện.
        """
        checks = []
        
        # Common checks for all UCs
        checks.append("Verify applicant identity and authorization")
        checks.append("Check document completeness and authenticity")
        checks.append("Validate data consistency across fields")
        
        # UC-specific checks
        if uc_type == "UC-01":
            checks.append("Verify business name is not already registered")
            checks.append("Check charter capital meets minimum requirements")
            checks.append("Validate registered address is valid and not blacklisted")
        
        elif uc_type == "UC-02":
            checks.append("Verify registration_id exists in database")
            checks.append("Confirm amendment is allowed for this business type")
            checks.append("Check amendment history for patterns or issues")
        
        elif uc_type == "UC-03":
            checks.append("Verify termination reason is legally valid")
            checks.append("Check for outstanding obligations or liabilities")
            checks.append("Confirm proper notification to stakeholders")
        
        elif uc_type == "UC-04":
            checks.append("Verify authorization scope is within legal limits")
            checks.append("Check legal representative credentials and authority")
            checks.append("Validate signature and seal authenticity")
        
        elif uc_type == "UC-05":
            checks.append("Verify new business lines require licensing")
            checks.append("Check business lines against prohibited activities")
            checks.append("Validate compliance with sector-specific regulations")
        
        return checks
    
    def _get_relevant_regulations(self, uc_type: str) -> List[str]:
        """
        Get relevant regulations for UC type.
        
        EN: References to applicable Vietnamese business laws.
        VI: Tham chiếu đến luật doanh nghiệp Việt Nam áp dụng.
        """
        # Common regulations for all UCs
        common_regs = [
            "Law on Enterprises 2020 (Luật Doanh nghiệp 2020)",
            "Decree 01/2021/NĐ-CP on Business Registration (Nghị định 01/2021/NĐ-CP)",
        ]
        
        # UC-specific regulations
        uc_specific_regs = {
            "UC-01": [
                "Article 27-31: Business registration procedures",
                "Article 44-46: Business registration dossier",
            ],
            "UC-02": [
                "Article 32-36: Amendment of business registration",
                "Article 47-49: Amendment procedures and timeline",
            ],
            "UC-03": [
                "Article 37-40: Business dissolution and termination",
                "Article 50-52: Liquidation procedures",
            ],
            "UC-04": [
                "Article 15-20: Legal representative authority",
                "Article 153-156: Authorization and delegation",
            ],
            "UC-05": [
                "Article 41-43: Business line management",
                "Article 28: Conditional business lines",
            ],
        }
        
        return common_regs + uc_specific_regs.get(uc_type, [])


# ============================================================================
# GLOBAL RULE ADVISOR SINGLETON
# ============================================================================

_global_rule_advisor: RuleAdvisor = None


def get_rule_advisor(enabled: bool = True) -> RuleAdvisor:
    """
    Get global RuleAdvisor singleton.
    
    EN: Returns shared rule advisor instance (creates if not exists).
    VI: Trả về instance advisor quy tắc dùng chung (tạo nếu chưa tồn tại).
    
    Args:
        enabled: Whether advisor is enabled (default: True)
    
    Returns:
        RuleAdvisor: Global singleton instance
    """
    global _global_rule_advisor
    
    if _global_rule_advisor is None:
        _global_rule_advisor = RuleAdvisor(enabled=enabled)
        logger.info("Global RuleAdvisor created")
    
    return _global_rule_advisor


def reset_rule_advisor() -> None:
    """
    Reset global rule advisor (for testing only).
    
    EN: Clears global advisor singleton to allow reconfiguration.
    VI: Xóa advisor singleton để cho phép cấu hình lại.
    
    WARNING: Only use in tests, never in production.
    """
    global _global_rule_advisor
    _global_rule_advisor = None
    logger.warning("Global RuleAdvisor reset (testing only)")

