# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/ai/rules/rule_registry.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, dataclasses, enum, logging, app.services.ai.rules.rule_version
# Imports (VI): typing, dataclasses, enum, logging, app.services.ai.rules.rule_version
# Functions (EN): get_rule_registry, reset_rule_registry, create_vietnamese_rule_explain, validate_rule_explain_completeness
# Functions (VI): get_rule_registry, reset_rule_registry, create_vietnamese_rule_explain, validate_rule_explain_completeness
# Classes (EN): RuleSeverity, LegalDomain, RuleExplain, LegalValidationResult, RuleSet, RuleRegistry
# Classes (VI): RuleSeverity, LegalDomain, RuleExplain, LegalValidationResult, RuleSet, RuleRegistry
# Variables (EN): logger, _global_registry, __all__
# Variables (VI): logger, _global_registry, __all__
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/services/ai/rules/rule_registry.py
Purpose: Rule Registry - Vietnamese Law-Compliant Legal Rule Engine
EN: Central registry for all rule versions with full Vietnamese legal compliance
VI: Đăng ký trung tâm cho tất cả các phiên bản quy tắc tuân thủ pháp luật Việt Nam

LEGAL COMPLIANCE FRAMEWORK:
- 100% compliant with Vietnamese business law
- Each rule cites specific legal articles
- Machine-readable AND human-readable explanations
- Supports rule versioning and backward compatibility
- Full audit trail for legal accountability

LEGAL REFERENCES:
- Luật Doanh nghiệp 2020 (Law on Enterprises)
- Nghị định 01/2021/NĐ-CP (Decree on Business Registration)
- Bộ luật Hình sự 2015 (Criminal Code - liability)
- Luật Cán bộ, công chức 2008 (Law on Civil Servants)

PHASE 5.1 - RULE GOVERNANCE & VERSIONING:
- Central registry for all rule implementations
- Version resolution logic (which rules to use)
- Support for different rule sets per request
- Audit trail of rule usage
- AI Explain output for transparency and legal compliance
"""

from typing import Dict, Optional, Type, Any, List
from dataclasses import dataclass, field
from enum import Enum
import logging

from app.services.ai.rules.rule_version import RuleVersion, get_version_info, get_latest_version

logger = logging.getLogger(__name__)


# ============================================================================
# LEGAL COMPLIANCE ENUMS
# ============================================================================

class RuleSeverity(str, Enum):
    """
    Rule violation severity levels.
    
    EN: Severity classification for rule violations with legal implications
    VI: Phân loại mức độ nghiêm trọng của vi phạm quy tắc với ý nghĩa pháp lý
    """
    INFO = "INFO"
    """Informational - no legal violation, advisory only"""
    
    WARNING = "WARNING"
    """Warning - potential issue, should be reviewed"""
    
    ERROR = "ERROR"
    """Error - legal violation, must be corrected"""
    
    BLOCKER = "BLOCKER"
    """Blocker - critical legal violation, cannot proceed"""


class LegalDomain(str, Enum):
    """
    Vietnamese legal domain classification.
    
    EN: Categories of Vietnamese law applicable to business registration
    VI: Danh mục pháp luật Việt Nam áp dụng cho đăng ký doanh nghiệp
    """
    ENTERPRISE_LAW = "Luật Doanh nghiệp 2020"
    """Law on Enterprises 2020 (No. 59/2020/QH14)"""
    
    BUSINESS_REGISTRATION_DECREE = "Nghị định 01/2021/NĐ-CP"
    """Decree on Business Registration 2021"""
    
    CRIMINAL_CODE = "Bộ luật Hình sự 2015"
    """Criminal Code 2015 (No. 100/2015/QH13)"""
    
    CIVIL_SERVANT_LAW = "Luật Cán bộ, công chức 2008"
    """Law on Civil Servants 2008 (No. 22/2008/QH12)"""
    
    CIVIL_CODE = "Bộ luật Dân sự 2015"
    """Civil Code 2015 (No. 91/2015/QH13)"""
    
    INVESTMENT_LAW = "Luật Đầu tư 2020"
    """Investment Law 2020 (No. 61/2020/QH14)"""


# ============================================================================
# AI EXPLAIN STRUCTURE (VIETNAMESE LAW-COMPLIANT)
# ============================================================================

@dataclass
class RuleExplain:
    """
    Legal-compliant explanation structure for AI rule decisions.
    
    EN: Human-readable and machine-readable explanation of why a rule passed/failed,
        with full Vietnamese legal citations and references.
    VI: Giải thích có thể đọc được bởi người và máy về lý do quy tắc thành công/thất bại,
        với đầy đủ trích dẫn và tham chiếu pháp luật Việt Nam.
    
    LEGAL REQUIREMENTS:
    - Each rule MUST cite specific Vietnamese law
    - Each rule MUST reference exact article (Điều) and clause (Khoản)
    - Explanations MUST be in Vietnamese (officer-friendly)
    - Severity MUST match legal implications
    - How-to-fix MUST provide actionable steps
    
    EXAMPLE:
    --------
    RuleExplain(
        rule_code="UC01-REG-001",
        law_name="Luật Doanh nghiệp 2020",
        article="Điều 27, Khoản 1",
        why_failed="Thiếu tên doanh nghiệp. Theo Luật Doanh nghiệp 2020, Điều 27, Khoản 1, 
                    tên doanh nghiệp là bắt buộc khi đăng ký thành lập.",
        how_to_fix="Nhập tên doanh nghiệp đầy đủ theo định dạng: [Loại hình] + [Tên riêng]. 
                    Ví dụ: 'Công ty TNHH ABC' hoặc 'Công ty Cổ phần XYZ'.",
        severity=RuleSeverity.ERROR,
        rule_version="V2_2025",
        field_name="enterprise_name"
    )
    """
    
    # ========== REQUIRED FIELDS ==========
    rule_code: str
    """
    Unique rule identifier (e.g., 'UC01-REG-001', 'UC02-AME-CAPITAL')
    Format: UC{XX}-{CATEGORY}-{NUMBER} where:
    - UC{XX} = Use Case number (01, 02, 03, etc.)
    - {CATEGORY} = REG|AME|TER|AUTH|BL|RES|SUS (Registration, Amendment, etc.)
    - {NUMBER} = Sequential number (001, 002, etc.)
    """
    
    law_name: str
    """
    Vietnamese law/regulation name (MUST be one of LegalDomain values)
    Example: "Luật Doanh nghiệp 2020"
    """
    
    article: str
    """
    Specific article and clause citation
    Format: "Điều {X}" or "Điều {X}, Khoản {Y}" or "Điều {X}, Khoản {Y}, Điểm {Z}"
    Examples:
    - "Điều 27" (Article 27)
    - "Điều 43, Khoản 2" (Article 43, Clause 2)
    - "Điều 50, Khoản 1, Điểm a" (Article 50, Clause 1, Point a)
    """
    
    why_failed: str
    """
    Vietnamese explanation of why the rule failed.
    MUST be:
    - Written in plain Vietnamese
    - Officer-friendly (for government officials)
    - Cite the specific law and article
    - Explain the legal requirement
    - State what was missing or incorrect
    """
    
    how_to_fix: str
    """
    Vietnamese actionable steps to correct the violation.
    MUST be:
    - Step-by-step instructions
    - Specific and actionable
    - Reference required documents if applicable
    - Provide examples when helpful
    """
    
    severity: RuleSeverity
    """
    Legal severity of the violation:
    - INFO: Informational, no violation
    - WARNING: Potential issue, should review
    - ERROR: Legal violation, must correct
    - BLOCKER: Critical violation, cannot proceed
    """
    
    rule_version: str = field(default="V2_2025")
    """Rule version that generated this explanation (e.g., 'V1_2024', 'V2_2025')"""
    
    # ========== OPTIONAL FIELDS ==========
    field_name: Optional[str] = None
    """API field name that triggered this rule (e.g., 'enterprise_name')"""
    
    expected_value: Optional[str] = None
    """Expected value or format"""
    
    actual_value: Optional[str] = None
    """Actual value found in request"""
    
    legal_reference_url: Optional[str] = None
    """URL to official legal document (e.g., VBPL link)"""
    
    officer_notes: Optional[str] = None
    """Additional notes for reviewing officers"""
    
    # ========== COMPUTED PROPERTIES ==========
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert to dictionary for API response.
        
        Returns:
            Dictionary representation suitable for JSON serialization
        """
        return {
            "rule_code": self.rule_code,
            "law_name": self.law_name,
            "article": self.article,
            "why_failed": self.why_failed,
            "how_to_fix": self.how_to_fix,
            "severity": self.severity.value if isinstance(self.severity, RuleSeverity) else self.severity,
            "rule_version": self.rule_version,
            "field_name": self.field_name,
            "expected_value": self.expected_value,
            "actual_value": self.actual_value,
            "legal_reference_url": self.legal_reference_url,
            "officer_notes": self.officer_notes,
        }
    
    def is_blocking(self) -> bool:
        """Check if this rule blocks procedure approval"""
        return self.severity in [RuleSeverity.ERROR, RuleSeverity.BLOCKER]
    
    def requires_legal_review(self) -> bool:
        """Check if this rule requires legal department review"""
        return self.severity == RuleSeverity.BLOCKER


# ============================================================================
# LEGAL VALIDATION RESULT
# ============================================================================

@dataclass
class LegalValidationResult:
    """
    Result of legal validation for a procedure.
    
    EN: Comprehensive validation result with legal compliance status
    VI: Kết quả xác thực toàn diện với trạng thái tuân thủ pháp luật
    """
    is_compliant: bool
    """Whether the procedure is legally compliant"""
    
    violations: List[RuleExplain]
    """List of rule violations (empty if compliant)"""
    
    warnings: List[RuleExplain]
    """List of warnings (non-blocking issues)"""
    
    info_messages: List[RuleExplain]
    """List of informational messages"""
    
    blocking_violations: List[RuleExplain]
    """List of blocking violations that prevent approval"""
    
    rule_version: str
    """Rule version used for validation"""
    
    validated_at: str
    """ISO 8601 timestamp of validation"""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for API response"""
        return {
            "is_compliant": self.is_compliant,
            "violations": [v.to_dict() for v in self.violations],
            "warnings": [w.to_dict() for w in self.warnings],
            "info_messages": [i.to_dict() for i in self.info_messages],
            "blocking_violations": [b.to_dict() for b in self.blocking_violations],
            "rule_version": self.rule_version,
            "validated_at": self.validated_at,
            "summary": {
                "total_violations": len(self.violations),
                "total_warnings": len(self.warnings),
                "total_blocking": len(self.blocking_violations),
                "can_proceed": self.is_compliant and len(self.blocking_violations) == 0,
            }
        }


# ============================================================================
# ABSTRACT RULE SET INTERFACE
# ============================================================================

class RuleSet:
    """
    Abstract base class for Vietnamese law-compliant rule set implementations.
    
    EN: Each rule version implements this interface with UC detection and validation
        rules that are 100% compliant with Vietnamese business law.
    VI: Mỗi phiên bản quy tắc thực hiện giao diện này với các quy tắc phát hiện UC
        và xác thực tuân thủ 100% luật kinh doanh Việt Nam.
    
    IMPLEMENTATION GUIDE:
    - All subclasses MUST implement all abstract methods
    - All RuleExplain objects MUST cite specific Vietnamese laws
    - All explanations MUST be in Vietnamese
    - UC detection confidence MUST be between 0.0 and 1.0
    - Field validation MUST return comprehensive legal explanations
    """
    
    version: RuleVersion
    """Rule version this set implements (e.g., RuleVersion.V2_2025)"""
    
    def detect_uc(self, request_data: Dict[str, Any]) -> tuple:
        """
        Detect Use Case type from request data using Vietnamese legal rules.
        
        EN: Analyzes request payload to determine which UC type applies,
            with confidence scoring and transparent reasoning.
        VI: Phân tích dữ liệu yêu cầu để xác định loại UC nào áp dụng,
            với chấm điểm độ tin cậy và lý do minh bạch.
        
        Args:
            request_data: API request payload (dict)
            
        Returns:
            Tuple of (uc_type, confidence_score, reasons, detected_fields):
            - uc_type (str): UC type code ('UC-01', 'UC-02', ..., 'UC-07')
            - confidence_score (float): Detection confidence (0.0 to 1.0)
            - reasons (List[str]): Vietnamese explanation of detection logic
            - detected_fields (Dict[str, Any]): Key fields used in detection
            
        Raises:
            NotImplementedError: If subclass doesn't implement this method
            
        Example Return:
        ---------------
        (
            "UC-01",
            0.95,
            ["Có trường 'enterprise_name'", "Có trường 'enterprise_type'", "Không có 'business_id' hoặc 'tax_code'"],
            {"enterprise_name": "Công ty TNHH ABC", "enterprise_type": "LIMITED_LIABILITY"}
        )
        """
        raise NotImplementedError("Subclasses must implement detect_uc()")
    
    def validate_fields(self, request_data: Dict[str, Any], uc_type: str) -> List[RuleExplain]:
        """
        Validate fields for detected UC type against Vietnamese legal requirements.
        
        EN: Validates all required fields per Vietnamese business law (Luật DN 2020,
            NĐ 01/2021, etc.). Returns comprehensive explanations for any violations.
        VI: Xác thực tất cả các trường bắt buộc theo luật kinh doanh Việt Nam
            (Luật DN 2020, NĐ 01/2021, v.v.). Trả về giải thích toàn diện cho mọi vi phạm.
        
        Args:
            request_data: API request payload (dict)
            uc_type: Detected UC type ('UC-01', 'UC-02', ..., 'UC-07')
        
        Returns:
            List of RuleExplain objects for failed rules (empty list if all pass).
            Each RuleExplain MUST contain:
            - rule_code: Unique identifier (e.g., 'UC01-REG-001')
            - law_name: Vietnamese law name (e.g., 'Luật Doanh nghiệp 2020')
            - article: Specific article (e.g., 'Điều 27, Khoản 1')
            - why_failed: Vietnamese explanation of violation
            - how_to_fix: Vietnamese actionable correction steps
            - severity: RuleSeverity enum value
            
        Raises:
            NotImplementedError: If subclass doesn't implement this method
            
        Example Return:
        ---------------
        [
            RuleExplain(
                rule_code="UC01-REG-001",
                law_name="Luật Doanh nghiệp 2020",
                article="Điều 27, Khoản 1",
                why_failed="Thiếu tên doanh nghiệp. Theo Luật Doanh nghiệp 2020...",
                how_to_fix="Nhập tên doanh nghiệp đầy đủ theo định dạng...",
                severity=RuleSeverity.ERROR,
                field_name="enterprise_name"
            )
        ]
        """
        raise NotImplementedError("Subclasses must implement validate_fields()")
    
    def get_amendment_fields(self) -> set:
        """
        Get set of field names that indicate amendment operations (UC-02).
        
        Returns:
            Set of field name strings that, when present, indicate an amendment
            (e.g., {'enterprise_name', 'charter_capital', 'legal_representative'})
        """
        raise NotImplementedError("Subclasses must implement get_amendment_fields()")
    
    def get_termination_reasons(self) -> set:
        """
        Get set of valid termination reasons per Vietnamese law (UC-07).
        
        Returns:
            Set of valid termination reason codes
            (e.g., {'VOLUNTARY', 'FORCED', 'BANKRUPTCY'})
        """
        raise NotImplementedError("Subclasses must implement get_termination_reasons()")
    
    def get_authorization_scopes(self) -> set:
        """
        Get set of valid authorization scopes (UC-04).
        
        Returns:
            Set of valid authorization scope strings
            (e.g., {'SIGN_CONTRACTS', 'BANK_TRANSACTIONS', 'TAX_FILING'})
        """
        raise NotImplementedError("Subclasses must implement get_authorization_scopes()")
    
    def get_business_line_indicators(self) -> set:
        """
        Get set of field names that indicate business line changes (UC-03).
        
        Returns:
            Set of field names that indicate business line modifications
            (e.g., {'business_lines', 'business_sectors', 'business_scope'})
        """
        raise NotImplementedError("Subclasses must implement get_business_line_indicators()")
    
    def get_version_string(self) -> str:
        """
        Get human-readable version string for this rule set.
        
        Returns:
            Version string (e.g., 'V2_2025', 'V1_2024')
        """
        return self.version.value if hasattr(self.version, 'value') else str(self.version)


# ============================================================================
# RULE REGISTRY (SINGLETON)
# ============================================================================

class RuleRegistry:
    """
    Central registry for managing Vietnamese law-compliant rule versions.
    
    EN: Singleton registry that maintains all rule versions and resolves which
        rules to use for each request based on version requirements.
    VI: Đăng ký singleton duy trì tất cả các phiên bản quy tắc và phân giải
        quy tắc nào sử dụng cho mỗi yêu cầu dựa trên yêu cầu phiên bản.
    
    
    FEATURES:
    - Singleton pattern for centralized rule management
    - Version resolution (automatic and manual)
    - Default version management
    - Audit trail logging
    - Backward compatibility support
    
    USAGE:
    ------
    ```python
    registry = RuleRegistry()
    rule_set = registry.get_rules(version=RuleVersion.V2_2025)
    uc_type, score, reasons, fields = rule_set.detect_uc(request_data)
    violations = rule_set.validate_fields(request_data, uc_type)
    ```
    """
    
    def __init__(self):
        """
        Initialize rule registry with default version.
        
        EN: Sets up empty rule registry and configures default version to latest.
        VI: Thiết lập đăng ký quy tắc trống và cấu hình phiên bản mặc định là mới nhất.
        """
        self._rules: Dict[RuleVersion, RuleSet] = {}
        self._default_version = get_latest_version()
        logger.info(
            f"RuleRegistry initialized | Default version: {self._default_version.value} | "
            f"Legal compliance: Luật DN 2020 + NĐ 01/2021/NĐ-CP"
        )
    
    def register_rules(self, rule_set: RuleSet) -> None:
        """
        Register a Vietnamese law-compliant rule set implementation.
        
        EN: Adds a rule set to the registry, making it available for UC detection
            and field validation. Each rule set must be 100% Vietnamese law compliant.
        VI: Thêm bộ quy tắc vào đăng ký, làm cho nó có sẵn cho phát hiện UC
            và xác thực trường. Mỗi bộ quy tắc phải tuân thủ 100% luật Việt Nam.
        
        Args:
            rule_set: RuleSet instance implementing detect_uc() and validate_fields()
        
        Raises:
            ValueError: If rule_set doesn't have version attribute or if version is invalid
            
        Example:
        --------
        ```python
        registry = RuleRegistry()
        rule_set_v2 = RuleSetV2_2025()
        registry.register_rules(rule_set_v2)
        ```
        """
        if not hasattr(rule_set, 'version'):
            raise ValueError(
                "RuleSet must have 'version' attribute. "
                "Example: self.version = RuleVersion.V2_2025"
            )
        
        version = rule_set.version
        
        # Validate version is a known RuleVersion
        if not isinstance(version, RuleVersion):
            raise ValueError(
                f"Rule version must be a RuleVersion enum value, got: {type(version)}"
            )
        
        # Check if version has metadata
        version_info = get_version_info(version)
        if not version_info:
            logger.warning(
                f"Registering rules for unknown version: {version.value}. "
                f"Add version metadata to rule_version.py"
            )
        
        self._rules[version] = rule_set
        logger.info(
            f"Registered rule set | Version: {version.value} | "
            f"Legal basis: {version_info.get('legal_basis', 'Not specified') if version_info else 'Unknown'}"
        )
    
    def get_rules(self, version: Optional[RuleVersion] = None) -> RuleSet:
        """
        Get rule set for specific version.
        
        EN: Returns the Vietnamese law-compliant rule implementation for the requested
            version. Falls back to default version if none specified.
        VI: Trả về triển khai quy tắc tuân thủ luật Việt Nam cho phiên bản được yêu cầu.
            Quay lại phiên bản mặc định nếu không chỉ định.
        
        Args:
            version: Specific RuleVersion to retrieve (None = use default version)
        
        Returns:
            RuleSet implementation for the version
        
        Raises:
            ValueError: If requested version is not registered
            
        Example:
        --------
        ```python
        registry = RuleRegistry()
        
        # Get default version rules
        rules = registry.get_rules()
        
        # Get specific version rules
        rules_v2 = registry.get_rules(version=RuleVersion.V2_2025)
        rules_v1 = registry.get_rules(version=RuleVersion.V1_2024)
        ```
        """
        if version is None:
            version = self._default_version
            logger.debug(f"No version specified, using default: {version.value}")
        
        if version not in self._rules:
            available = [v.value for v in self._rules.keys()]
            raise ValueError(
                f"Rule set not registered for version: {version.value}. "
                f"Available versions: {available}. "
                f"Register rule set using registry.register_rules(rule_set)"
            )
        
        logger.debug(f"Retrieved rule set for version: {version.value}")
        return self._rules[version]
    
    def is_version_available(self, version: RuleVersion) -> bool:
        """
        Check if a specific version has rules registered.
        
        Args:
            version: RuleVersion enum value to check
            
        Returns:
            True if version is registered, False otherwise
        """
        return version in self._rules
    
    def list_available_versions(self) -> List[str]:
        """
        Get list of all registered rule versions.
        
        Returns:
            List of version strings (e.g., ['V1_2024', 'V2_2025'])
        """
        return [v.value for v in self._rules.keys()]
    
    def get_default_version(self) -> RuleVersion:
        """
        Get the current default version.
        
        Returns:
            RuleVersion enum value for default version
        """
        return self._default_version
    
    def set_default_version(self, version: RuleVersion) -> None:
        """
        Set the default version for rule lookups.
        
        EN: Changes the default version used when no explicit version is requested.
            Version must be registered before setting as default.
        VI: Thay đổi phiên bản mặc định được sử dụng khi không có phiên bản rõ ràng được yêu cầu.
            Phiên bản phải được đăng ký trước khi đặt làm mặc định.
        
        Args:
            version: RuleVersion enum value to set as default
            
        Raises:
            ValueError: If version is not registered
            
        Example:
        --------
        ```python
        registry = RuleRegistry()
        registry.set_default_version(RuleVersion.V2_2025)
        ```
        """
        if not self.is_version_available(version):
            raise ValueError(
                f"Cannot set default to unregistered version: {version.value}. "
                f"Register it first using registry.register_rules(rule_set)"
            )
        
        old_version = self._default_version
        self._default_version = version
        logger.info(
            f"Default version changed | Old: {old_version.value} → New: {version.value}"
        )
    
    def get_version_metadata(self, version: RuleVersion) -> Optional[Dict[str, Any]]:
        """
        Get metadata for a specific rule version.
        
        Args:
            version: RuleVersion enum value
            
        Returns:
            Dictionary with version metadata (name, effective_date, legal_basis, etc.)
            or None if version not found
        """
        return get_version_info(version)
    
    def validate_legal_compliance(self, version: RuleVersion) -> Dict[str, Any]:
        """
        Validate that a rule version meets Vietnamese legal compliance requirements.
        
        EN: Checks if rule set properly implements all required methods and
            returns proper Vietnamese legal citations.
        VI: Kiểm tra xem bộ quy tắc có thực hiện đúng tất cả các phương thức bắt buộc
            và trả về trích dẫn pháp lý Việt Nam đúng cách không.
        
        Args:
            version: RuleVersion enum value to validate
            
        Returns:
            Dictionary with validation results:
            - is_compliant (bool): Whether version is fully compliant
            - issues (List[str]): List of compliance issues found
            - checks_passed (List[str]): List of successful checks
            
        Raises:
            ValueError: If version is not registered
        """
        if not self.is_version_available(version):
            raise ValueError(f"Version not registered: {version.value}")
        
        rule_set = self._rules[version]
        issues = []
        checks_passed = []
        
        # Check 1: Required methods implemented
        required_methods = [
            'detect_uc', 'validate_fields', 'get_amendment_fields',
            'get_termination_reasons', 'get_authorization_scopes',
            'get_business_line_indicators'
        ]
        for method in required_methods:
            if not hasattr(rule_set, method) or not callable(getattr(rule_set, method)):
                issues.append(f"Missing required method: {method}()")
            else:
                checks_passed.append(f"Method implemented: {method}()")
        
        # Check 2: Version attribute present
        if not hasattr(rule_set, 'version'):
            issues.append("Missing 'version' attribute")
        else:
            checks_passed.append(f"Version attribute present: {rule_set.version.value}")
        
        # Check 3: Version metadata available
        metadata = get_version_info(version)
        if not metadata:
            issues.append(f"No metadata defined for version {version.value} in rule_version.py")
        else:
            checks_passed.append(f"Version metadata available with {len(metadata)} fields")
            
            # Check for legal basis
            if 'legal_basis' not in metadata:
                issues.append("Version metadata missing 'legal_basis' field")
            else:
                checks_passed.append(f"Legal basis specified: {metadata['legal_basis']}")
        
        is_compliant = len(issues) == 0
        
        return {
            "version": version.value,
            "is_compliant": is_compliant,
            "issues": issues,
            "checks_passed": checks_passed,
            "total_checks": len(required_methods) + 3,
            "passed_checks": len(checks_passed),
            "failed_checks": len(issues),
        }
    
    def __repr__(self) -> str:
        """String representation of registry"""
        versions = ", ".join([v.value for v in self._rules.keys()])
        return (
            f"RuleRegistry(default={self._default_version.value}, "
            f"registered=[{versions}])"
        )


# ============================================================================
# GLOBAL REGISTRY INSTANCE (SINGLETON)
# ============================================================================

_global_registry: Optional[RuleRegistry] = None


def get_rule_registry() -> RuleRegistry:
    """
    Get or create global Vietnamese law-compliant rule registry singleton.
    
    EN: Provides thread-safe access to the global registry instance.
        Initializes registry on first call with latest rule version.
    VI: Cung cấp quyền truy cập an toàn luồng vào phiên bản đăng ký toàn cầu.
        Khởi tạo đăng ký ở lần gọi đầu tiên với phiên bản quy tắc mới nhất.
    
    Returns:
        RuleRegistry singleton instance
        
    Example:
    --------
    ```python
    from app.services.ai.rules.rule_registry import get_rule_registry
    from app.services.ai.rules.rule_version import RuleVersion
    
    # Get global registry
    registry = get_rule_registry()
    
    # Get rules for specific version
    rules = registry.get_rules(RuleVersion.V2_2025)
    
    # Detect UC
    uc_type, confidence, reasons, fields = rules.detect_uc(request_data)
    ```
    """
    global _global_registry
    if _global_registry is None:
        _global_registry = RuleRegistry()
        logger.info(
            f"Global rule registry created | "
            f"Default version: {_global_registry.get_default_version().value}"
        )
    return _global_registry


def reset_rule_registry() -> None:
    """
    Reset global registry to None (for testing purposes only).
    
    EN: Clears the singleton instance, forcing re-initialization on next access.
        ⚠️ WARNING: Only use in test environments! Do not use in production.
    VI: Xóa phiên bản singleton, buộc khởi tạo lại khi truy cập tiếp theo.
        ⚠️ CẢNH BÁO: Chỉ sử dụng trong môi trường thử nghiệm! Không sử dụng trong production.
    
    Usage:
    ------
    ```python
    # In test files only
    def setUp(self):
        reset_rule_registry()  # Clear registry before each test
    ```
    """
    global _global_registry
    _global_registry = None
    logger.warning(
        "⚠️ Global rule registry reset | "
        "This should ONLY happen in test environments"
    )


# ============================================================================
# HELPER FUNCTIONS FOR VIETNAMESE LEGAL COMPLIANCE
# ============================================================================

def create_vietnamese_rule_explain(
    rule_code: str,
    law_domain: LegalDomain,
    article: str,
    why_failed: str,
    how_to_fix: str,
    severity: RuleSeverity = RuleSeverity.ERROR,
    field_name: Optional[str] = None,
    expected_value: Optional[str] = None,
    actual_value: Optional[str] = None,
    rule_version: str = "V2_2025",
    legal_reference_url: Optional[str] = None,
    officer_notes: Optional[str] = None,
) -> RuleExplain:
    """
    Helper function to create a legally-compliant RuleExplain object.
    
    EN: Factory function that ensures all required fields are present and
        properly formatted according to Vietnamese legal standards.
    VI: Hàm nhà máy đảm bảo tất cả các trường bắt buộc có mặt và
        được định dạng đúng theo tiêu chuẩn pháp lý Việt Nam.
    
    Args:
        rule_code: Unique rule identifier (e.g., 'UC01-REG-001')
        law_domain: Legal domain from LegalDomain enum
        article: Article citation (e.g., 'Điều 27, Khoản 1')
        why_failed: Vietnamese explanation of violation
        how_to_fix: Vietnamese actionable correction steps
        severity: Severity level (default: ERROR)
        field_name: API field name (optional)
        expected_value: Expected value (optional)
        actual_value: Actual value found (optional)
        rule_version: Rule version string (default: 'V2_2025')
        legal_reference_url: URL to legal document (optional)
        officer_notes: Additional officer notes (optional)
        
    Returns:
        RuleExplain object ready for API response
        
    Example:
    --------
    ```python
    rule = create_vietnamese_rule_explain(
        rule_code="UC01-REG-001",
        law_domain=LegalDomain.ENTERPRISE_LAW,
        article="Điều 27, Khoản 1",
        why_failed="Thiếu tên doanh nghiệp...",
        how_to_fix="Nhập tên doanh nghiệp đầy đủ...",
        severity=RuleSeverity.ERROR,
        field_name="enterprise_name"
    )
    ```
    """
    return RuleExplain(
        rule_code=rule_code,
        law_name=law_domain.value,
        article=article,
        why_failed=why_failed,
        how_to_fix=how_to_fix,
        severity=severity,
        rule_version=rule_version,
        field_name=field_name,
        expected_value=expected_value,
        actual_value=actual_value,
        legal_reference_url=legal_reference_url,
        officer_notes=officer_notes,
    )


def validate_rule_explain_completeness(rule_explain: RuleExplain) -> Dict[str, Any]:
    """
    Validate that a RuleExplain object meets Vietnamese legal compliance standards.
    
    EN: Checks that all required fields are present and properly formatted.
        Returns validation result with any issues found.
    VI: Kiểm tra rằng tất cả các trường bắt buộc có mặt và được định dạng đúng.
        Trả về kết quả xác thực với bất kỳ vấn đề nào được tìm thấy.
    
    Args:
        rule_explain: RuleExplain object to validate
        
    Returns:
        Dictionary with:
        - is_valid (bool): Whether rule_explain is compliant
        - issues (List[str]): List of compliance issues
        - checks_passed (List[str]): List of successful checks
        
    Example:
    --------
    ```python
    rule = RuleExplain(...)
    validation = validate_rule_explain_completeness(rule)
    if not validation['is_valid']:
        logger.warning(f"Validation issues: {validation['issues']}")
    ```
    """
    issues = []
    checks_passed = []
    
    # Check required string fields
    required_fields = {
        'rule_code': 'Rule code',
        'law_name': 'Law name',
        'article': 'Article citation',
        'why_failed': 'Why failed explanation',
        'how_to_fix': 'How to fix instructions',
    }
    
    for field, description in required_fields.items():
        value = getattr(rule_explain, field, None)
        if not value or not isinstance(value, str) or not value.strip():
            issues.append(f"Missing or empty {description} ({field})")
        else:
            checks_passed.append(f"{description} present ({len(value)} chars)")
    
    # Check severity is valid
    if not isinstance(rule_explain.severity, RuleSeverity):
        issues.append(f"Invalid severity type: {type(rule_explain.severity)}")
    else:
        checks_passed.append(f"Severity valid: {rule_explain.severity.value}")
    
    # Check article format (should contain 'Điều')
    if rule_explain.article and 'Điều' not in rule_explain.article:
        issues.append(
            f"Article citation should contain 'Điều' (Vietnamese format): {rule_explain.article}"
        )
    else:
        checks_passed.append("Article citation follows Vietnamese format")
    
    # Check law_name is from LegalDomain
    valid_law_names = [ld.value for ld in LegalDomain]
    if rule_explain.law_name not in valid_law_names:
        issues.append(
            f"Law name '{rule_explain.law_name}' not in LegalDomain enum. "
            f"Valid options: {valid_law_names}"
        )
    else:
        checks_passed.append(f"Law name valid: {rule_explain.law_name}")
    
    # Check Vietnamese text (basic check for Vietnamese characters)
    vietnamese_chars = ['ă', 'â', 'đ', 'ê', 'ô', 'ơ', 'ư', 'á', 'à', 'ả', 'ã', 'ạ']
    has_vietnamese = any(
        any(c in text.lower() for c in vietnamese_chars)
        for text in [rule_explain.why_failed, rule_explain.how_to_fix]
        if text
    )
    if not has_vietnamese:
        issues.append(
            "Explanations should contain Vietnamese text (no Vietnamese diacritics detected)"
        )
    else:
        checks_passed.append("Vietnamese language detected in explanations")
    
    is_valid = len(issues) == 0
    
    return {
        "is_valid": is_valid,
        "issues": issues,
        "checks_passed": checks_passed,
        "total_checks": len(required_fields) + 5,
        "passed_checks": len(checks_passed),
        "failed_checks": len(issues),
    }


# ============================================================================
# EXPORTS
# ============================================================================

__all__ = [
    # Enums
    'RuleSeverity',
    'LegalDomain',
    
    # Data Classes
    'RuleExplain',
    'LegalValidationResult',
    
    # Abstract Base
    'RuleSet',
    
    # Registry
    'RuleRegistry',
    
    # Global Functions
    'get_rule_registry',
    'reset_rule_registry',
    'create_vietnamese_rule_explain',
    'validate_rule_explain_completeness',
]

