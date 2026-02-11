# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/ai/rules/rule_v2_2025.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, logging, app.services.ai.rules.rule_registry, app.services.ai.rules.rule_version
# Imports (VI): typing, logging, app.services.ai.rules.rule_registry, app.services.ai.rules.rule_version
# Functions (EN): none
# Functions (VI): none
# Classes (EN): RuleSetV2_2025
# Classes (VI): RuleSetV2_2025
# Variables (EN): logger
# Variables (VI): logger
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/services/ai/rules/rule_v2_2025.py
Purpose: Rule Set V2 (2025) - Enhanced UC detection rules
EN: Enhanced rule set with new UC variants and improved detection
VI: Tập hợp quy tắc nâng cao với các biến thể UC mới

PHASE 5.1 - RULE GOVERNANCE & VERSIONING:
- Enhanced rules for 2025 and beyond
- Supports new UC variants (e.g., UC-06 Resumption)
- Improved confidence scoring
- Backward compatible with V1 detection
"""

from typing import Dict, Any, Tuple, List
import logging

from app.services.ai.rules.rule_registry import RuleSet, RuleExplain
from app.services.ai.rules.rule_version import RuleVersion

logger = logging.getLogger(__name__)


class RuleSetV2_2025(RuleSet):
    """
    Rule Set V2 (2025) - Enhanced UC detection rules.
    
    EN: Enhanced rule set with new UC variants and improved detection.
        All V1 rules still apply, with additional rules for new UCs.
    VI: Tập hợp quy tắc nâng cao với các biến thể UC mới.
    
    New Features:
    - UC-06: Resumption (business resumption after suspension/termination)
    - UC-07: Temporary Suspension (temporary suspension of business)
    - Improved confidence scoring based on field combinations
    - Support for hierarchical field matching
    
    Rules (Priority Order):
    ------
    1. UC-01: registration_id missing → Registration (98%)
    2. UC-02: registration_id + amendment fields → Amendment (97%)
    3. UC-06: suspension_lift_request or resumption_request → Resumption (96%)
    4. UC-07: suspension_type or suspension_reason → Suspension (95%)
    5. UC-03: termination_reason → Termination (94%)
    6. UC-04: authorization_scope → Authorization (93%)
    7. UC-05: business_line_changes → Business Lines (92%)
    8. Default: registration_id only → UC-02 (70%)
    """
    
    version = RuleVersion.V2_2025
    
    # ========== AMENDMENT FIELD INDICATORS ==========
    # Extended in V2 with more amendment types
    AMENDMENT_FIELDS = {
        # Original fields
        "charter_capital_change",
        "capital_change",
        "headquarters_change",
        "legal_representative_change",
        "member_shareholder_change",
        "business_line_change",
        "name_change",
        "address_change",
        "phone_change",
        "email_change",
        # V2 additions
        "organizational_structure_change",
        "board_member_change",
        "shareholder_change",
        "governance_change",
        "production_facility_change",
        "warehouse_change",
        "office_change",
    }
    
    # ========== SUSPENSION INDICATORS (NEW IN V2) ==========
    SUSPENSION_INDICATORS = {
        "suspension_type",
        "suspension_reason",
        "suspension_period",
        "suspension_effective_date",
    }
    
    # ========== RESUMPTION INDICATORS (NEW IN V2) ==========
    RESUMPTION_INDICATORS = {
        "suspension_lift_request",
        "resumption_request",
        "resumption_effective_date",
        "resume_reason",
    }
    
    # ========== TERMINATION REASON INDICATORS ==========
    TERMINATION_REASONS = {
        "BANKRUPTCY",
        "MERGER",
        "CONSOLIDATION",
        "LEGAL_DISSOLUTION",
        "VOLUNTARY_DISSOLUTION",
        "ADMINISTRATIVE_DISSOLUTION",
        "RETIREMENT",
        "OTHER",
    }
    
    # ========== AUTHORIZATION SCOPE INDICATORS ==========
    AUTHORIZATION_SCOPES = {
        "FULL_AUTHORITY",
        "LIMITED_AUTHORITY",
        "SPECIFIC_TRANSACTION",
        "AMENDMENT_AUTHORITY",
        "BORROWING_AUTHORITY",
        "PROPERTY_DISPOSAL",
        "SIGNING_AUTHORITY",  # V2 new scope
        "REPRESENTATION_AUTHORITY",  # V2 new scope
    }
    
    # ========== BUSINESS LINE INDICATORS ==========
    BUSINESS_LINE_INDICATORS = {
        "business_line_changes",
        "new_business_lines",
        "removed_business_lines",
        "business_line_modifications",
    }
    
    def detect_uc(self, request_data: Dict[str, Any]) -> Tuple[str, float, list, dict]:
        """
        Detect UC type from request data using V2 rules.
        
        EN: Enhanced detection with new UC variants and better scoring.
        VI: Phát hiện nâng cao với các biến thể UC mới.
        
        Args:
            request_data: API request payload
        
        Returns:
            (uc_type, confidence_score, reasons, detected_fields)
        """
        
        reasons = []
        detected_fields = {}
        
        # Extract key fields
        registration_id = request_data.get("registration_id") or request_data.get("id")
        termination_reason = request_data.get("termination_reason")
        authorization_scope = request_data.get("authorization_scope")
        business_line_changes = self._has_business_line_changes(request_data)
        amendment_fields = self._detect_amendment_fields(request_data)
        suspension_indicators = self._detect_suspension_indicators(request_data)
        resumption_indicators = self._detect_resumption_indicators(request_data)
        
        # Rule 1: UC-01 Detection (Registration)
        if not registration_id:
            reasons.append("registration_id is absent → New business registration")
            detected_fields["registration_id"] = "missing"
            return ("UC-01", 0.98, reasons, detected_fields)
        
        detected_fields["registration_id"] = registration_id
        
        # Rule 2: UC-02 Detection (Amendment)
        if amendment_fields:
            reasons.append(f"registration_id present + amendment fields detected: {amendment_fields}")
            detected_fields["amendment_fields"] = amendment_fields
            return ("UC-02", 0.97, reasons, detected_fields)
        
        # Rule 3: UC-06 Detection (Resumption) - V2 NEW
        if resumption_indicators:
            reasons.append(f"resumption indicators detected: {resumption_indicators}")
            detected_fields["resumption_indicators"] = resumption_indicators
            return ("UC-06", 0.96, reasons, detected_fields)
        
        # Rule 4: UC-07 Detection (Temporary Suspension) - V2 NEW
        if suspension_indicators:
            reasons.append(f"suspension indicators detected: {suspension_indicators}")
            detected_fields["suspension_indicators"] = suspension_indicators
            return ("UC-07", 0.95, reasons, detected_fields)
        
        # Rule 5: UC-03 Detection (Termination)
        if termination_reason:
            reasons.append(f"termination_reason present: {termination_reason}")
            detected_fields["termination_reason"] = termination_reason
            return ("UC-03", 0.94, reasons, detected_fields)
        
        # Rule 6: UC-04 Detection (Authorization)
        if authorization_scope:
            reasons.append(f"authorization_scope present: {authorization_scope}")
            detected_fields["authorization_scope"] = authorization_scope
            return ("UC-04", 0.93, reasons, detected_fields)
        
        # Rule 7: UC-05 Detection (Business Lines)
        if business_line_changes:
            reasons.append("business_line_changes detected")
            detected_fields["business_line_changes"] = business_line_changes
            return ("UC-05", 0.92, reasons, detected_fields)
        
        # Default: registration_id only → UC-02 (amendment query)
        # Slightly higher confidence in V2 with better default handling
        reasons.append("registration_id present but no specific UC markers → Default to amendment query")
        return ("UC-02", 0.70, reasons, detected_fields)
    
    def _detect_amendment_fields(self, request_data: Dict[str, Any]) -> list:
        """Detect amendment field indicators in request"""
        found_fields = []
        for field in self.AMENDMENT_FIELDS:
            if request_data.get(field) is not None:
                found_fields.append(field)
        return found_fields
    
    def _detect_suspension_indicators(self, request_data: Dict[str, Any]) -> list:
        """Detect temporary suspension indicators (V2 NEW)"""
        found_indicators = []
        for indicator in self.SUSPENSION_INDICATORS:
            if request_data.get(indicator) is not None:
                found_indicators.append(indicator)
        return found_indicators
    
    def _detect_resumption_indicators(self, request_data: Dict[str, Any]) -> list:
        """Detect resumption indicators (V2 NEW)"""
        found_indicators = []
        for indicator in self.RESUMPTION_INDICATORS:
            if request_data.get(indicator) is not None:
                found_indicators.append(indicator)
        return found_indicators
    
    def _has_business_line_changes(self, request_data: Dict[str, Any]) -> bool:
        """Check if business line changes are indicated"""
        for indicator in self.BUSINESS_LINE_INDICATORS:
            if request_data.get(indicator) is not None:
                return True
        return False
    
    def get_amendment_fields(self) -> set:
        """Get set of field names that indicate amendments"""
        return self.AMENDMENT_FIELDS.copy()
    
    def get_termination_reasons(self) -> set:
        """Get set of valid termination reasons"""
        return self.TERMINATION_REASONS.copy()
    
    def get_authorization_scopes(self) -> set:
        """Get set of valid authorization scopes"""
        return self.AUTHORIZATION_SCOPES.copy()
    
    def get_business_line_indicators(self) -> set:
        """Get set of business line change indicators"""
        return self.BUSINESS_LINE_INDICATORS.copy()
    
    # V2 New Methods
    
    def get_suspension_indicators(self) -> set:
        """Get set of temporary suspension indicators (V2 NEW)"""
        return self.SUSPENSION_INDICATORS.copy()
    
    def get_resumption_indicators(self) -> set:
        """Get set of resumption indicators (V2 NEW)"""
        return self.RESUMPTION_INDICATORS.copy()
    
    # ========== AI EXPLAIN - FIELD VALIDATION ==========
    
    def validate_fields(self, request_data: Dict[str, Any], uc_type: str) -> List[RuleExplain]:
        """
        Validate fields for detected UC type and return explanations.
        
        EN: Returns list of rule violations with human-readable Vietnamese explanations.
        VI: Trả về danh sách vi phạm quy tắc với giải thích tiếng Việt.
        
        Args:
            request_data: API request payload
            uc_type: Detected UC type (UC-01, UC-02, etc.)
        
        Returns:
            List of RuleExplain objects for failed rules
        """
        explains = []
        
        if uc_type == "UC-01":
            explains.extend(self._validate_uc01_registration(request_data))
        elif uc_type == "UC-02":
            explains.extend(self._validate_uc02_amendment(request_data))
        elif uc_type == "UC-03":
            explains.extend(self._validate_uc03_termination(request_data))
        elif uc_type == "UC-04":
            explains.extend(self._validate_uc04_authorization(request_data))
        elif uc_type == "UC-05":
            explains.extend(self._validate_uc05_business_lines(request_data))
        elif uc_type == "UC-06":
            explains.extend(self._validate_uc06_resumption(request_data))
        elif uc_type == "UC-07":
            explains.extend(self._validate_uc07_suspension(request_data))
        
        return explains
    
    def _validate_uc01_registration(self, data: Dict[str, Any]) -> List[RuleExplain]:
        """Validate UC-01 Registration fields"""
        explains = []
        
        # Required: company_name
        if not data.get("company_name"):
            explains.append(RuleExplain(
                rule_code="UC01-REG-001",
                law_name="Luật Doanh nghiệp 2020",
                article="Điều 27, Khoản 1",
                why_failed="Thiếu tên doanh nghiệp. Tên doanh nghiệp là thông tin bắt buộc khi đăng ký thành lập.",
                how_to_fix="Nhập tên doanh nghiệp đầy đủ theo đúng quy định: không trùng tên, không vi phạm thuần phong mỹ tục.",
                rule_version=self.version.value,
                severity="ERROR",
                field_name="company_name",
                expected_value="Tên doanh nghiệp hợp lệ (không trống)",
                actual_value=None
            ))
        
        # Required: charter_capital
        if not data.get("charter_capital"):
            explains.append(RuleExplain(
                rule_code="UC01-REG-002",
                law_name="Luật Doanh nghiệp 2020",
                article="Điều 30, Khoản 2",
                why_failed="Thiếu vốn điều lệ. Doanh nghiệp phải công bố vốn điều lệ tại thời điểm thành lập.",
                how_to_fix="Nhập số vốn điều lệ (VNĐ) mà các thành viên cam kết góp. Tối thiểu: 0 VNĐ (theo quy định mới).",
                rule_version=self.version.value,
                severity="ERROR",
                field_name="charter_capital",
                expected_value="Số tiền > 0",
                actual_value=None
            ))
        
        # Required: headquarters_address
        if not data.get("headquarters_address"):
            explains.append(RuleExplain(
                rule_code="UC01-REG-003",
                law_name="Luật Doanh nghiệp 2020",
                article="Điều 27, Khoản 3",
                why_failed="Thiếu địa chỉ trụ sở chính. Địa chỉ trụ sở chính là nơi liên hệ chính thức của doanh nghiệp.",
                how_to_fix="Nhập địa chỉ trụ sở chính đầy đủ: số nhà, đường, phường/xã, quận/huyện, tỉnh/thành phố.",
                rule_version=self.version.value,
                severity="ERROR",
                field_name="headquarters_address",
                expected_value="Địa chỉ đầy đủ",
                actual_value=None
            ))
        
        # Required: legal_representative
        if not data.get("legal_representative"):
            explains.append(RuleExplain(
                rule_code="UC01-REG-004",
                law_name="Luật Doanh nghiệp 2020",
                article="Điều 13",
                why_failed="Thiếu người đại diện theo pháp luật. Mọi doanh nghiệp phải có ít nhất 01 người đại diện.",
                how_to_fix="Chỉ định người đại diện theo pháp luật (Giám đốc/Tổng giám đốc/Chủ tịch HĐQT) với thông tin CMND/CCCD.",
                rule_version=self.version.value,
                severity="ERROR",
                field_name="legal_representative",
                expected_value="Thông tin người đại diện",
                actual_value=None
            ))
        
        # Required: business_lines
        if not data.get("business_lines"):
            explains.append(RuleExplain(
                rule_code="UC01-REG-005",
                law_name="Luật Doanh nghiệp 2020",
                article="Điều 27, Khoản 4",
                why_failed="Thiếu ngành nghề kinh doanh. Doanh nghiệp phải khai báo ngành nghề đăng ký kinh doanh.",
                how_to_fix="Chọn ít nhất 01 mã ngành nghề theo Hệ thống ngành nghề kinh tế Việt Nam (VSIC 2018).",
                rule_version=self.version.value,
                severity="ERROR",
                field_name="business_lines",
                expected_value="Danh sách ngành nghề (ít nhất 1)",
                actual_value=None
            ))
        
        return explains
    
    def _validate_uc02_amendment(self, data: Dict[str, Any]) -> List[RuleExplain]:
        """Validate UC-02 Amendment fields"""
        explains = []
        
        # Required: registration_id (must exist for amendment)
        if not data.get("registration_id") and not data.get("id"):
            explains.append(RuleExplain(
                rule_code="UC02-AME-001",
                law_name="Luật Doanh nghiệp 2020",
                article="Điều 44",
                why_failed="Thiếu mã số doanh nghiệp. Thay đổi thông tin đăng ký chỉ áp dụng cho doanh nghiệp đã thành lập.",
                how_to_fix="Nhập mã số doanh nghiệp (MST) đã được cấp khi đăng ký thành lập.",
                rule_version=self.version.value,
                severity="ERROR",
                field_name="registration_id",
                expected_value="Mã số doanh nghiệp (10-13 số)",
                actual_value=None
            ))
        
        # At least one amendment field must be present
        amendment_fields = self._detect_amendment_fields(data)
        if not amendment_fields:
            explains.append(RuleExplain(
                rule_code="UC02-AME-002",
                law_name="Luật Doanh nghiệp 2020",
                article="Điều 44, Khoản 1",
                why_failed="Không phát hiện nội dung thay đổi. Hồ sơ thay đổi phải chỉ rõ thông tin nào được thay đổi.",
                how_to_fix="Khai báo ít nhất 01 nội dung thay đổi: vốn điều lệ, trụ sở, người đại diện, thành viên, ngành nghề, v.v.",
                rule_version=self.version.value,
                severity="ERROR",
                field_name="amendment_fields",
                expected_value="Ít nhất 1 trường thay đổi",
                actual_value="Không có trường nào"
            ))
        
        # Validate charter_capital_change if present
        if data.get("charter_capital_change"):
            capital_change = data["charter_capital_change"]
            if not isinstance(capital_change, dict):
                explains.append(RuleExplain(
                    rule_code="UC02-AME-CAPITAL",
                    law_name="Luật Doanh nghiệp 2020",
                    article="Điều 47",
                    why_failed="Thông tin thay đổi vốn điều lệ không đúng định dạng. Cần có: vốn cũ, vốn mới, phương thức thay đổi.",
                    how_to_fix="Cung cấp JSON với các trường: old_capital (số tiền cũ), new_capital (số tiền mới), change_method (tăng/giảm).",
                    rule_version=self.version.value,
                    severity="ERROR",
                    field_name="charter_capital_change",
                    expected_value="Object {old_capital, new_capital, change_method}",
                    actual_value=str(type(capital_change))
                ))
        
        return explains
    
    def _validate_uc03_termination(self, data: Dict[str, Any]) -> List[RuleExplain]:
        """Validate UC-03 Termination fields"""
        explains = []
        
        # Required: termination_reason
        termination_reason = data.get("termination_reason")
        if not termination_reason:
            explains.append(RuleExplain(
                rule_code="UC03-TER-001",
                law_name="Luật Doanh nghiệp 2020",
                article="Điều 207",
                why_failed="Thiếu lý do giải thể. Doanh nghiệp phải nêu rõ lý do giải thể theo quy định pháp luật.",
                how_to_fix=f"Chọn lý do giải thể hợp lệ: {', '.join(self.TERMINATION_REASONS)}",
                rule_version=self.version.value,
                severity="ERROR",
                field_name="termination_reason",
                expected_value=f"Một trong: {', '.join(self.TERMINATION_REASONS)}",
                actual_value=None
            ))
        elif termination_reason not in self.TERMINATION_REASONS:
            explains.append(RuleExplain(
                rule_code="UC03-TER-002",
                law_name="Luật Doanh nghiệp 2020",
                article="Điều 207",
                why_failed=f"Lý do giải thể không hợp lệ: '{termination_reason}'. Lý do giải thể phải thuộc danh sách quy định.",
                how_to_fix=f"Chọn lý do hợp lệ: {', '.join(self.TERMINATION_REASONS)}",
                rule_version=self.version.value,
                severity="ERROR",
                field_name="termination_reason",
                expected_value=f"Một trong: {', '.join(self.TERMINATION_REASONS)}",
                actual_value=termination_reason
            ))
        
        return explains
    
    def _validate_uc04_authorization(self, data: Dict[str, Any]) -> List[RuleExplain]:
        """Validate UC-04 Authorization fields"""
        explains = []
        
        # Required: authorization_scope
        auth_scope = data.get("authorization_scope")
        if not auth_scope:
            explains.append(RuleExplain(
                rule_code="UC04-AUTH-001",
                law_name="Luật Doanh nghiệp 2020",
                article="Điều 14",
                why_failed="Thiếu phạm vi ủy quyền. Văn bản ủy quyền phải nêu rõ phạm vi quyền hạn được ủy quyền.",
                how_to_fix=f"Xác định phạm vi ủy quyền: {', '.join(self.AUTHORIZATION_SCOPES)}",
                rule_version=self.version.value,
                severity="ERROR",
                field_name="authorization_scope",
                expected_value=f"Một trong: {', '.join(self.AUTHORIZATION_SCOPES)}",
                actual_value=None
            ))
        elif auth_scope not in self.AUTHORIZATION_SCOPES:
            explains.append(RuleExplain(
                rule_code="UC04-AUTH-002",
                law_name="Luật Doanh nghiệp 2020",
                article="Điều 14",
                why_failed=f"Phạm vi ủy quyền không hợp lệ: '{auth_scope}'. Phạm vi phải thuộc danh sách quy định.",
                how_to_fix=f"Chọn phạm vi hợp lệ: {', '.join(self.AUTHORIZATION_SCOPES)}",
                rule_version=self.version.value,
                severity="ERROR",
                field_name="authorization_scope",
                expected_value=f"Một trong: {', '.join(self.AUTHORIZATION_SCOPES)}",
                actual_value=auth_scope
            ))
        
        return explains
    
    def _validate_uc05_business_lines(self, data: Dict[str, Any]) -> List[RuleExplain]:
        """Validate UC-05 Business Lines fields"""
        explains = []
        
        # Require at least one business line change indicator
        if not self._has_business_line_changes(data):
            explains.append(RuleExplain(
                rule_code="UC05-BIZ-001",
                law_name="Luật Doanh nghiệp 2020",
                article="Điều 44, Khoản 1c",
                why_failed="Không phát hiện thay đổi ngành nghề kinh doanh. Hồ sơ phải chỉ rõ ngành nghề nào được thay đổi.",
                how_to_fix="Cung cấp: business_line_changes (danh sách thay đổi), new_business_lines (thêm mới), hoặc removed_business_lines (ngừng kinh doanh).",
                rule_version=self.version.value,
                severity="ERROR",
                field_name="business_line_changes",
                expected_value="Ít nhất 1 trường business_line_*",
                actual_value="Không có"
            ))
        
        return explains
    
    def _validate_uc06_resumption(self, data: Dict[str, Any]) -> List[RuleExplain]:
        """Validate UC-06 Resumption fields (V2 NEW)"""
        explains = []
        
        # Require resumption request
        if not data.get("resumption_request") and not data.get("suspension_lift_request"):
            explains.append(RuleExplain(
                rule_code="UC06-RES-001",
                law_name="Luật Doanh nghiệp 2020",
                article="Điều 216",
                why_failed="Thiếu yêu cầu hoạt động trở lại. Doanh nghiệp phải nộp đơn đề nghị hoạt động trở lại sau khi bị tạm ngừng.",
                how_to_fix="Cung cấp thông tin: resumption_request (lý do hoạt động lại), resumption_effective_date (ngày dự kiến hoạt động).",
                rule_version=self.version.value,
                severity="ERROR",
                field_name="resumption_request",
                expected_value="Yêu cầu hoạt động trở lại",
                actual_value=None
            ))
        
        return explains
    
    def _validate_uc07_suspension(self, data: Dict[str, Any]) -> List[RuleExplain]:
        """Validate UC-07 Suspension fields (V2 NEW)"""
        explains = []
        
        # Require suspension type or reason
        if not data.get("suspension_type") and not data.get("suspension_reason"):
            explains.append(RuleExplain(
                rule_code="UC07-SUS-001",
                law_name="Luật Doanh nghiệp 2020",
                article="Điều 216",
                why_failed="Thiếu loại/lý do tạm ngừng hoạt động. Doanh nghiệp phải khai báo lý do tạm ngừng kinh doanh.",
                how_to_fix="Cung cấp: suspension_type (tạm ngừng tự nguyện/bắt buộc) hoặc suspension_reason (lý do cụ thể).",
                rule_version=self.version.value,
                severity="ERROR",
                field_name="suspension_type",
                expected_value="Loại/lý do tạm ngừng",
                actual_value=None
            ))
        
        return explains

