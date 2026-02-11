# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/ai/advisors/base_advisor.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): abc, typing, dataclasses, enum, logging
# Imports (VI): abc, typing, dataclasses, enum, logging
# Functions (EN): none
# Functions (VI): none
# Classes (EN): AdvisorySeverity, AdvisoryOutput, BaseAdvisor
# Classes (VI): AdvisorySeverity, AdvisoryOutput, BaseAdvisor
# Variables (EN): logger
# Variables (VI): logger
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/services/ai/advisors/base_advisor.py
Purpose: Base Advisor abstract class for AI advisory system
EN: Abstract interface for advisory services (NON-OVERRIDING)
VI: Giao diện trừu tượng cho dịch vụ tư vấn (KHÔNG GHI ĐÈ)

PHASE 5.4 - AI ADVISOR (NON-OVERRIDING):
- Advisory output only - never overrides decisions
- Provides supplementary guidance for human review
- Only runs for WARN / ESCALATE decisions
"""

from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any
from dataclasses import dataclass
from enum import Enum
import logging

logger = logging.getLogger(__name__)


# ============================================================================
# ADVISORY OUTPUT DATA MODEL
# ============================================================================

class AdvisorySeverity(str, Enum):
    """
    Severity level of advisory guidance.
    
    EN: How critical the advisory information is for human review.
    VI: Mức độ quan trọng của thông tin tư vấn cho xem xét thủ công.
    """
    INFO = "INFO"           # Informational - nice to know
    CAUTION = "CAUTION"     # Exercise caution - review carefully
    CRITICAL = "CRITICAL"   # Critical - requires immediate attention


@dataclass
class AdvisoryOutput:
    """
    Advisory output from AI advisor (NON-OVERRIDING).
    
    EN: Contains supplementary guidance for WARN/ESCALATE decisions.
        NEVER overrides UC, confidence, or action.
    VI: Chứa hướng dẫn bổ sung cho quyết định WARN/ESCALATE.
        KHÔNG BAO GIỜ ghi đè UC, độ tin cậy, hoặc hành động.
    
    CRITICAL DESIGN PRINCIPLE:
    --------------------------
    This is ADVISORY ONLY. The original FlowDecision remains unchanged.
    Advisors provide context, suggestions, and warnings for human reviewers,
    but cannot modify the routing decision.
    
    Fields:
    -------
    advisor_type: Type of advisor (RULE / LLM)
    severity: INFO / CAUTION / CRITICAL
    recommendations: List of actionable recommendations
    warnings: List of potential issues or concerns
    context: Additional context for human review
    confidence_note: Explanation of why confidence is low/medium
    suggested_checks: List of validation checks to perform
    relevant_regulations: References to applicable regulations
    """
    
    advisor_type: str  # "RULE" / "LLM"
    severity: AdvisorySeverity
    recommendations: List[str]
    warnings: List[str] = None
    context: Dict[str, Any] = None
    confidence_note: Optional[str] = None
    suggested_checks: Optional[List[str]] = None
    relevant_regulations: Optional[List[str]] = None
    
    def __post_init__(self):
        """Initialize optional fields"""
        if self.warnings is None:
            self.warnings = []
        if self.context is None:
            self.context = {}
        if self.suggested_checks is None:
            self.suggested_checks = []
        if self.relevant_regulations is None:
            self.relevant_regulations = []
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            "advisor_type": self.advisor_type,
            "severity": self.severity.value,
            "recommendations": self.recommendations,
            "warnings": self.warnings,
            "context": self.context,
            "confidence_note": self.confidence_note,
            "suggested_checks": self.suggested_checks,
            "relevant_regulations": self.relevant_regulations,
        }


# ============================================================================
# BASE ADVISOR ABSTRACT CLASS
# ============================================================================

class BaseAdvisor(ABC):
    """
    Abstract base class for AI advisors (NON-OVERRIDING).
    
    EN: Provides supplementary guidance for WARN/ESCALATE decisions.
        Advisors observe decisions but NEVER modify them.
    VI: Cung cấp hướng dẫn bổ sung cho quyết định WARN/ESCALATE.
        Advisor quan sát quyết định nhưng KHÔNG BAO GIỜ sửa đổi chúng.
    
    DESIGN PRINCIPLES:
    ------------------
    1. ADVISORY ONLY - Never override UC, confidence, or action
    2. Runs post-decision - After FlowRouter makes decision
    3. Conditional execution - Only for WARN / ESCALATE actions
    4. Non-blocking - Failures don't affect routing decision
    5. Type-safe - Full type hints throughout
    
    Subclasses:
    -----------
    - RuleAdvisor: Deterministic rule-based advisor (default)
    - LLMAdvisor: Optional LLM-based advisor (OFF by default)
    """
    
    def __init__(self, advisor_name: str, enabled: bool = True):
        """
        Initialize base advisor.
        
        Args:
            advisor_name: Name of the advisor (e.g., "RuleAdvisor", "LLMAdvisor")
            enabled: Whether advisor is enabled (default: True)
        """
        self.advisor_name = advisor_name
        self.enabled = enabled
        logger.info(f"{advisor_name} initialized (enabled={enabled})")
    
    def should_advise(self, decision_action: str) -> bool:
        """
        Check if advisor should run for this decision.
        
        EN: Advisor only runs for WARN / ESCALATE decisions.
        VI: Advisor chỉ chạy cho quyết định WARN / ESCALATE.
        
        Args:
            decision_action: Decision action (AUTO / WARN / ESCALATE)
        
        Returns:
            bool: True if advisor should run, False otherwise
        """
        if not self.enabled:
            logger.debug(f"{self.advisor_name} is disabled")
            return False
        
        # Only advise for WARN / ESCALATE
        should_run = decision_action in ["WARN", "ESCALATE"]
        
        if should_run:
            logger.info(
                f"{self.advisor_name} will run for {decision_action} decision"
            )
        else:
            logger.debug(
                f"{self.advisor_name} skipped for {decision_action} decision "
                "(only runs for WARN/ESCALATE)"
            )
        
        return should_run
    
    @abstractmethod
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
        Provide advisory guidance for decision (ABSTRACT METHOD).
        
        EN: Subclasses must implement this to generate advice.
        VI: Lớp con phải triển khai để tạo lời khuyên.
        
        CRITICAL: This method provides ADVISORY OUTPUT ONLY.
                  It NEVER modifies UC, confidence, or action.
        
        Args:
            uc_type: Selected Use Case (UC-01, UC-02, etc.)
            confidence_score: Confidence level (0.0-1.0)
            confidence_band: HIGH / MEDIUM / LOW
            decision_action: AUTO / WARN / ESCALATE
            detected_fields: Fields that influenced decision
            reasons: Decision factors
        
        Returns:
            AdvisoryOutput: Advisory guidance for human review
        """
        pass
    
    def advise(
        self,
        uc_type: str,
        confidence_score: float,
        confidence_band: str,
        decision_action: str,
        detected_fields: Dict[str, Any],
        reasons: List[str],
    ) -> Optional[AdvisoryOutput]:
        """
        Main entry point for advisory service.
        
        EN: Checks if advisor should run, then provides advice.
        VI: Kiểm tra nếu advisor nên chạy, sau đó cung cấp lời khuyên.
        
        Args:
            uc_type: Selected Use Case
            confidence_score: Confidence level
            confidence_band: Confidence band
            decision_action: Decision action
            detected_fields: Detected fields
            reasons: Decision reasons
        
        Returns:
            Optional[AdvisoryOutput]: Advisory output if advisor runs, None otherwise
        """
        try:
            # Check if advisor should run for this decision
            if not self.should_advise(decision_action):
                return None
            
            # Generate advisory output
            advisory = self.provide_advice(
                uc_type=uc_type,
                confidence_score=confidence_score,
                confidence_band=confidence_band,
                decision_action=decision_action,
                detected_fields=detected_fields,
                reasons=reasons,
            )
            
            logger.info(
                f"{self.advisor_name} provided {advisory.severity.value} "
                f"guidance for {uc_type} ({decision_action})"
            )
            
            return advisory
            
        except Exception as e:
            # Non-blocking: Log error but don't fail
            logger.error(
                f"{self.advisor_name} error (non-blocking): {e}",
                exc_info=True
            )
            return None
