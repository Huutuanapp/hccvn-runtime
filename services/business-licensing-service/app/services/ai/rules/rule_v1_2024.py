# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/ai/rules/rule_v1_2024.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, logging, app.services.ai.rules.rule_registry, app.services.ai.rules.rule_version
# Imports (VI): typing, logging, app.services.ai.rules.rule_registry, app.services.ai.rules.rule_version
# Functions (EN): none
# Functions (VI): none
# Classes (EN): RuleSetV1_2024
# Classes (VI): RuleSetV1_2024
# Variables (EN): logger
# Variables (VI): logger
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/services/ai/rules/rule_v1_2024.py
Purpose: Rule Set V1 (2024) - Original UC detection rules
EN: Initial rule set for UC detection (2024)
VI: Tập hợp quy tắc ban đầu để phát hiện UC (2024)

PHASE 5.1 - RULE GOVERNANCE & VERSIONING:
- Contains the original UC detection rules
- Extracted from original FlowRouter logic
- Maintains backward compatibility
- Reference implementation for rule versioning
"""

from typing import Dict, Any, Tuple, List
import logging

from app.services.ai.rules.rule_registry import RuleSet, RuleExplain
from app.services.ai.rules.rule_version import RuleVersion

logger = logging.getLogger(__name__)


class RuleSetV1_2024(RuleSet):
    """
    Rule Set V1 (2024) - Original UC detection rules.
    
    EN: Initial rule set for UC detection. Contains the original logic
        that was in FlowRouter before rule versioning was introduced.
    VI: Tập hợp quy tắc ban đầu để phát hiện UC.
    
    Rules:
    ------
    1. UC-01: registration_id is missing → New registration
    2. UC-02: registration_id + amendment fields → Amendment
    3. UC-03: termination_reason present → Termination
    4. UC-04: authorization_scope present → Authorization
    5. UC-05: business_line_changes present → Business line changes
    6. Default: registration_id only → UC-02 (amendment query)
    """
    
    version = RuleVersion.V1_2024
    
    # ========== AMENDMENT FIELD INDICATORS ==========
    AMENDMENT_FIELDS = {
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
        Detect UC type from request data using V1 rules.
        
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
        
        # Rule 3: UC-03 Detection (Termination)
        if termination_reason:
            reasons.append(f"termination_reason present: {termination_reason}")
            detected_fields["termination_reason"] = termination_reason
            return ("UC-03", 0.96, reasons, detected_fields)
        
        # Rule 4: UC-04 Detection (Authorization)
        if authorization_scope:
            reasons.append(f"authorization_scope present: {authorization_scope}")
            detected_fields["authorization_scope"] = authorization_scope
            return ("UC-04", 0.95, reasons, detected_fields)
        
        # Rule 5: UC-05 Detection (Business Lines)
        if business_line_changes:
            reasons.append("business_line_changes detected")
            detected_fields["business_line_changes"] = business_line_changes
            return ("UC-05", 0.94, reasons, detected_fields)
        
        # Default: registration_id only → UC-02 (amendment query)
        reasons.append("registration_id present but no specific UC markers → Default to amendment query")
        return ("UC-02", 0.65, reasons, detected_fields)
    
    def _detect_amendment_fields(self, request_data: Dict[str, Any]) -> list:
        """Detect amendment field indicators in request"""
        found_fields = []
        for field in self.AMENDMENT_FIELDS:
            if request_data.get(field) is not None:
                found_fields.append(field)
        return found_fields
    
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
    
    # ========== AI EXPLAIN - FIELD VALIDATION (V1) ==========
    
    def validate_fields(self, request_data: Dict[str, Any], uc_type: str) -> List[RuleExplain]:
        """
        Validate fields for detected UC type (V1 rules).
        
        EN: V1 validation - simpler than V2, basic required field checks.
        VI: Xác thực V1 - đơn giản hơn V2, kiểm tra trường bắt buộc cơ bản.
        
        Args:
            request_data: API request payload
            uc_type: Detected UC type
        
        Returns:
            List of RuleExplain objects for failed rules
        """
        explains = []
        
        if uc_type == "UC-01":
            # Basic registration validation
            if not request_data.get("company_name"):
                explains.append(RuleExplain(
                    rule_code="UC01-REG-001-V1",
                    law_name="Luật Doanh nghiệp 2020",
                    article="Điều 27",
                    why_failed="Thiếu tên doanh nghiệp (V1 rule).",
                    how_to_fix="Nhập tên doanh nghiệp.",
                    rule_version=self.version.value,
                    severity="ERROR",
                    field_name="company_name"
                ))
        
        elif uc_type == "UC-02":
            # Basic amendment validation
            if not request_data.get("registration_id") and not request_data.get("id"):
                explains.append(RuleExplain(
                    rule_code="UC02-AME-001-V1",
                    law_name="Luật Doanh nghiệp 2020",
                    article="Điều 44",
                    why_failed="Thiếu mã số doanh nghiệp (V1 rule).",
                    how_to_fix="Nhập MST doanh nghiệp.",
                    rule_version=self.version.value,
                    severity="ERROR",
                    field_name="registration_id"
                ))
        
        elif uc_type == "UC-03":
            # Basic termination validation
            if not request_data.get("termination_reason"):
                explains.append(RuleExplain(
                    rule_code="UC03-TER-001-V1",
                    law_name="Luật Doanh nghiệp 2020",
                    article="Điều 207",
                    why_failed="Thiếu lý do giải thể (V1 rule).",
                    how_to_fix="Nhập lý do giải thể.",
                    rule_version=self.version.value,
                    severity="ERROR",
                    field_name="termination_reason"
                ))
        
        # V1 returns basic explains - V2 has more detailed validation
        return explains

