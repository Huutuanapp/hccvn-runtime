# ============================================
# File: hccvn-runtime/services/policy-service/app/services/engine/business_rules.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, app.schemas.business_validation, re
# Imports (VI): typing, app.schemas.business_validation, re
# Functions (EN): none
# Functions (VI): none
# Classes (EN): BusinessRulesEngine
# Classes (VI): BusinessRulesEngine
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/policy-service/app/services/engine/business_rules.py
"""
Vietnamese Business Registration Rules Engine.
Implements compliance checks per Decree 168/2025/ND-CP.
"""
from typing import List
from app.schemas.business_validation import (
    BusinessRegistrationRequest,
    BusinessAmendmentRequest,
    ValidationIssue,
    ValidationSeverity,
)
import re

class BusinessRulesEngine:
    """
    Validates business registration and amendment requests against Vietnamese law.
    """
    
    def __init__(self, policy_version: str = "2026.01.26"):
        self.policy_version = policy_version
    
    def validate_registration(self, request: BusinessRegistrationRequest) -> List[ValidationIssue]:
        """
        Validate business registration request.
        
        Returns list of validation issues (empty if all checks pass).
        """
        issues = []
        
        # VAL-025: Electronic Authentication (Optional but recommended)
        if request.submission_method == "PAPER" and not request.electronic_signature:
            issues.append(ValidationIssue(
                code="VAL-025",
                field="electronic_signature",
                message="Electronic signature not provided. Paper submission will take longer to process.",
                severity=ValidationSeverity.INFO,
                decree_reference="Decree 168/2025 Article 15.2"
            ))
        elif request.submission_method in ["ONLINE", "ONLINE_EKYC"] and not request.electronic_signature:
            issues.append(ValidationIssue(
                code="VAL-025",
                field="electronic_signature",
                message="Electronic signature required for online submission.",
                severity=ValidationSeverity.ERROR,
                decree_reference="Decree 168/2025 Article 15.2"
            ))
        
        # VAL-026: Beneficial Owners Disclosure
        if request.enterprise_type in ["COMPANY_LIMITED_LIABILITY", "JOINT_STOCK_COMPANY"]:
            if not request.beneficial_owners or len(request.beneficial_owners) == 0:
                issues.append(ValidationIssue(
                    code="VAL-026",
                    field="beneficial_owners",
                    message="Beneficial owners disclosure required for limited liability and joint stock companies.",
                    severity=ValidationSeverity.WARNING,
                    decree_reference="Decree 168/2025 Article 22.3"
                ))
            elif len(request.beneficial_owners) > 50:
                issues.append(ValidationIssue(
                    code="VAL-026",
                    field="beneficial_owners",
                    message="Excessive number of beneficial owners. Maximum recommended is 50.",
                    severity=ValidationSeverity.WARNING,
                    decree_reference="Decree 168/2025 Article 22.4"
                ))
        
        # VAL-027: Business Line Level 4 Validation
        if not request.business_line_level_4_validated:
            issues.append(ValidationIssue(
                code="VAL-027",
                field="business_line_level_4_validated",
                message="Business lines must be validated against Level 4 VSIC classification.",
                severity=ValidationSeverity.ERROR,
                decree_reference="Decree 168/2025 Article 18.1"
            ))
        
        if request.business_lines and len(request.business_lines) > 20:
            issues.append(ValidationIssue(
                code="VAL-027",
                field="business_lines",
                message="Too many business lines declared. Maximum allowed is 20 per decree.",
                severity=ValidationSeverity.ERROR,
                decree_reference="Decree 168/2025 Article 18.2"
            ))
        
        # VAL-028: Enterprise Name Validation
        issues.extend(self._validate_enterprise_name(request.enterprise_name))
        
        # VAL-029: Citizen ID Validation
        issues.extend(self._validate_citizen_id(request.responsible_person_citizen_id))
        
        # VAL-030: Charter Capital (for applicable enterprise types)
        if request.enterprise_type == "JOINT_STOCK_COMPANY":
            if not request.charter_capital or request.charter_capital < 0:
                issues.append(ValidationIssue(
                    code="VAL-030",
                    field="charter_capital",
                    message="Charter capital required for Joint Stock Companies.",
                    severity=ValidationSeverity.ERROR,
                    decree_reference="Enterprise Law 2020 Article 111"
                ))
        
        return issues
    
    def validate_amendment(self, request: BusinessAmendmentRequest) -> List[ValidationIssue]:
        """
        Validate business amendment request.
        
        Returns list of validation issues.
        """
        issues = []
        
        # Validate registration ID format
        if not re.match(r"^REG-\d{8}-[A-F0-9]{8}$", request.registration_id):
            issues.append(ValidationIssue(
                code="VAL-031",
                field="registration_id",
                message="Invalid registration ID format. Expected: REG-YYYYMMDD-XXXXXXXX",
                severity=ValidationSeverity.ERROR,
                decree_reference="Internal Standard REG-2025"
            ))
        
        # Validate amendment type
        allowed_amendment_types = [
            "GENERAL_INFO",
            "OWNERSHIP_CHANGE",
            "BUSINESS_LINE_CHANGE",
            "CAPITAL_INCREASE",
            "CAPITAL_DECREASE",
            "LEGAL_REP_CHANGE"
        ]
        
        if request.amendment_type not in allowed_amendment_types:
            issues.append(ValidationIssue(
                code="VAL-032",
                field="amendment_type",
                message=f"Invalid amendment type. Allowed: {', '.join(allowed_amendment_types)}",
                severity=ValidationSeverity.ERROR,
                decree_reference="Decree 168/2025 Article 25"
            ))
        
        # Validate changes are not empty
        if not request.changes or len(request.changes) == 0:
            issues.append(ValidationIssue(
                code="VAL-033",
                field="changes",
                message="Amendment must specify at least one change.",
                severity=ValidationSeverity.ERROR,
                decree_reference="Decree 168/2025 Article 25.3"
            ))
        
        return issues
    
    def _validate_enterprise_name(self, name: str) -> List[ValidationIssue]:
        """Validate enterprise name per Vietnamese regulations."""
        issues = []
        
        # Prohibited words (sample - real list is much longer)
        prohibited_words = [
            "COMMUNIST PARTY",
            "GOVERNMENT",
            "NATIONAL ASSEMBLY",
            "POLICE",
            "MILITARY",
            "STATE BANK"
        ]
        
        name_upper = name.upper()
        for word in prohibited_words:
            if word in name_upper:
                issues.append(ValidationIssue(
                    code="VAL-028",
                    field="enterprise_name",
                    message=f"Enterprise name contains prohibited word: '{word}'",
                    severity=ValidationSeverity.ERROR,
                    decree_reference="Decree 168/2025 Article 17.1"
                ))
        
        # Must not be all numbers
        if name.replace(" ", "").isdigit():
            issues.append(ValidationIssue(
                code="VAL-028",
                field="enterprise_name",
                message="Enterprise name cannot consist only of numbers.",
                severity=ValidationSeverity.ERROR,
                decree_reference="Decree 168/2025 Article 17.2"
            ))
        
        return issues
    
    def _validate_citizen_id(self, citizen_id: str) -> List[ValidationIssue]:
        """Validate Vietnamese Citizen ID format."""
        issues = []
        
        # Remove spaces/dashes
        clean_id = citizen_id.replace(" ", "").replace("-", "")
        
        # Must be 9 or 12 digits (old format 9, new format 12)
        if not clean_id.isdigit():
            issues.append(ValidationIssue(
                code="VAL-029",
                field="responsible_person_citizen_id",
                message="Citizen ID must contain only digits.",
                severity=ValidationSeverity.ERROR,
                decree_reference="Law on Citizen Identification 2014"
            ))
        elif len(clean_id) not in [9, 12]:
            issues.append(ValidationIssue(
                code="VAL-029",
                field="responsible_person_citizen_id",
                message="Citizen ID must be 9 digits (old format) or 12 digits (new format).",
                severity=ValidationSeverity.ERROR,
                decree_reference="Law on Citizen Identification 2014"
            ))
        
        return issues
    
    def calculate_compliance_score(self, issues: List[ValidationIssue]) -> float:
        """
        Calculate compliance score based on validation issues.
        
        Score: 1.0 (perfect) to 0.0 (many critical errors)
        - ERROR: -0.2
        - WARNING: -0.05
        - INFO: -0.01
        """
        score = 1.0
        
        for issue in issues:
            if issue.severity == ValidationSeverity.ERROR:
                score -= 0.2
            elif issue.severity == ValidationSeverity.WARNING:
                score -= 0.05
            elif issue.severity == ValidationSeverity.INFO:
                score -= 0.01
        
        return max(0.0, min(1.0, score))
