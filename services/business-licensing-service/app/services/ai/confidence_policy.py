# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/ai/confidence_policy.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): enum, typing, dataclasses, logging
# Imports (VI): enum, typing, dataclasses, logging
# Functions (EN): get_confidence_policy, reset_confidence_policy
# Functions (VI): get_confidence_policy, reset_confidence_policy
# Classes (EN): DecisionAction, ConfidenceThresholds, ActionPolicy, ConfidencePolicyService
# Classes (VI): DecisionAction, ConfidenceThresholds, ActionPolicy, ConfidencePolicyService
# Variables (EN): logger, _global_policy_service
# Variables (VI): logger, _global_policy_service
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/services/ai/confidence_policy.py
Purpose: Confidence-based Action Policy for AI Flow Router
EN: Maps confidence scores to decision actions (AUTO / WARN / ESCALATE)
VI: Ánh xạ điểm tin cậy sang hành động quyết định (TỰ ĐỘNG / CẢNH BÁO / LÊN CẤP)

PHASE 5.2 - CONFIDENCE BANDS & FALLBACK STRATEGY:
- Confidence thresholds for automated processing
- Action resolution: AUTO, WARN, ESCALATE
- Fallback strategy for low-confidence detections
- Type-safe, deterministic policy
"""

from enum import Enum
from typing import Optional
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


# ============================================================================
# DECISION ACTION ENUM
# ============================================================================

class DecisionAction(str, Enum):
    """
    Decision action based on confidence score.
    
    EN: Action to take based on UC detection confidence level.
    VI: Hành động thực hiện dựa trên mức độ tự tin của phát hiện UC.
    
    Values:
    -------
    AUTO: Proceed automatically with detected UC
          (High confidence: ≥90%)
    
    WARN: Proceed with detected UC but log warning for review
          (Medium confidence: 70-89%)
    
    ESCALATE: Manual review required, cannot proceed automatically
              (Low confidence: <70%)
    """
    
    AUTO = "AUTO"           # Automatic processing (high confidence)
    WARN = "WARN"           # Proceed with warning (medium confidence)
    ESCALATE = "ESCALATE"   # Manual review required (low confidence)


# ============================================================================
# CONFIDENCE THRESHOLDS
# ============================================================================

class ConfidenceThresholds:
    """
    Confidence score thresholds for action determination.
    
    EN: Defines confidence bands that map to decision actions.
    VI: Định nghĩa các vùng tin cậy ánh xạ sang hành động quyết định.
    
    Bands:
    ------
    HIGH:   [0.90 - 1.00] → AUTO     (Proceed automatically)
    MEDIUM: [0.70 - 0.90) → WARN     (Proceed with warning)
    LOW:    [0.00 - 0.70) → ESCALATE (Manual review required)
    """
    
    # High confidence threshold (AUTO action)
    HIGH_THRESHOLD: float = 0.90
    
    # Medium confidence threshold (WARN action)
    MEDIUM_THRESHOLD: float = 0.70
    
    # Low confidence threshold (ESCALATE action)
    # Any score below MEDIUM_THRESHOLD is LOW
    
    @classmethod
    def get_action(cls, confidence_score: float) -> DecisionAction:
        """
        Determine action based on confidence score.
        
        EN: Maps confidence score to decision action (AUTO/WARN/ESCALATE).
        VI: Ánh xạ điểm tin cậy sang hành động quyết định.
        
        Args:
            confidence_score: Confidence score (0.0 - 1.0)
        
        Returns:
            DecisionAction: AUTO, WARN, or ESCALATE
        
        Rules:
        ------
        - score >= 0.90: AUTO (high confidence)
        - 0.70 <= score < 0.90: WARN (medium confidence)
        - score < 0.70: ESCALATE (low confidence)
        """
        if confidence_score >= cls.HIGH_THRESHOLD:
            return DecisionAction.AUTO
        elif confidence_score >= cls.MEDIUM_THRESHOLD:
            return DecisionAction.WARN
        else:
            return DecisionAction.ESCALATE
    
    @classmethod
    def is_auto_processable(cls, confidence_score: float) -> bool:
        """Check if confidence is high enough for automatic processing"""
        return confidence_score >= cls.HIGH_THRESHOLD
    
    @classmethod
    def requires_manual_review(cls, confidence_score: float) -> bool:
        """Check if confidence is too low and requires manual review"""
        return confidence_score < cls.MEDIUM_THRESHOLD
    
    @classmethod
    def get_confidence_band(cls, confidence_score: float) -> str:
        """Get human-readable confidence band name"""
        if confidence_score >= cls.HIGH_THRESHOLD:
            return "HIGH"
        elif confidence_score >= cls.MEDIUM_THRESHOLD:
            return "MEDIUM"
        else:
            return "LOW"


# ============================================================================
# ACTION POLICY
# ============================================================================

@dataclass
class ActionPolicy:
    """
    Action policy with detailed reasoning.
    
    EN: Contains decision action with explanation and guidance.
    VI: Chứa hành động quyết định kèm giải thích và hướng dẫn.
    """
    
    action: DecisionAction
    confidence_score: float
    confidence_band: str
    reasoning: str
    guidance: str
    
    def is_auto_processable(self) -> bool:
        """Check if action allows automatic processing"""
        return self.action == DecisionAction.AUTO
    
    def requires_warning(self) -> bool:
        """Check if action requires warning"""
        return self.action == DecisionAction.WARN
    
    def requires_escalation(self) -> bool:
        """Check if action requires escalation"""
        return self.action == DecisionAction.ESCALATE


# ============================================================================
# CONFIDENCE POLICY SERVICE
# ============================================================================

class ConfidencePolicyService:
    """
    Service for confidence-based action policy.
    
    EN: Provides action determination and guidance based on confidence scores.
    VI: Cung cấp xác định hành động và hướng dẫn dựa trên điểm tin cậy.
    """
    
    def __init__(
        self,
        high_threshold: Optional[float] = None,
        medium_threshold: Optional[float] = None
    ):
        """
        Initialize confidence policy service.
        
        Args:
            high_threshold: Custom high confidence threshold (default: 0.90)
            medium_threshold: Custom medium confidence threshold (default: 0.70)
        """
        self.high_threshold = high_threshold or ConfidenceThresholds.HIGH_THRESHOLD
        self.medium_threshold = medium_threshold or ConfidenceThresholds.MEDIUM_THRESHOLD
        
        # Validate thresholds
        if not (0.0 <= self.medium_threshold <= self.high_threshold <= 1.0):
            raise ValueError(
                f"Invalid thresholds: medium={self.medium_threshold}, high={self.high_threshold}. "
                f"Must satisfy: 0.0 <= medium <= high <= 1.0"
            )
        
        logger.info(
            f"ConfidencePolicyService initialized: "
            f"high_threshold={self.high_threshold}, "
            f"medium_threshold={self.medium_threshold}"
        )
    
    def get_action(self, confidence_score: float) -> DecisionAction:
        """
        Get decision action for confidence score.
        
        EN: Determine action (AUTO/WARN/ESCALATE) based on confidence.
        VI: Xác định hành động dựa trên mức độ tin cậy.
        
        Args:
            confidence_score: Confidence score (0.0 - 1.0)
        
        Returns:
            DecisionAction: AUTO, WARN, or ESCALATE
        """
        if confidence_score >= self.high_threshold:
            return DecisionAction.AUTO
        elif confidence_score >= self.medium_threshold:
            return DecisionAction.WARN
        else:
            return DecisionAction.ESCALATE
    
    def resolve_action_policy(
        self,
        confidence_score: float,
        uc_type: Optional[str] = None
    ) -> ActionPolicy:
        """
        Resolve complete action policy with reasoning and guidance.
        
        EN: Returns ActionPolicy with action, reasoning, and next steps.
        VI: Trả về ActionPolicy với hành động, lý do và bước tiếp theo.
        
        Args:
            confidence_score: Confidence score (0.0 - 1.0)
            uc_type: Optional UC type for context
        
        Returns:
            ActionPolicy with action, reasoning, and guidance
        """
        action = self.get_action(confidence_score)
        confidence_band = self._get_confidence_band(confidence_score)
        
        # Generate reasoning and guidance based on action
        if action == DecisionAction.AUTO:
            reasoning = (
                f"High confidence ({confidence_score:.1%}) exceeds threshold ({self.high_threshold:.1%}). "
                f"UC detection is reliable for automatic processing."
            )
            guidance = "Proceed automatically with detected UC workflow."
            
        elif action == DecisionAction.WARN:
            reasoning = (
                f"Medium confidence ({confidence_score:.1%}) between thresholds "
                f"({self.medium_threshold:.1%} - {self.high_threshold:.1%}). "
                f"UC detection is reasonably reliable but warrants attention."
            )
            guidance = (
                "Proceed with detected UC but log warning for monitoring. "
                "Consider manual review if pattern persists."
            )
            
        else:  # ESCALATE
            reasoning = (
                f"Low confidence ({confidence_score:.1%}) below threshold ({self.medium_threshold:.1%}). "
                f"UC detection is uncertain and requires manual review."
            )
            guidance = (
                "Escalate to manual review. Do not proceed automatically. "
                "Human expert should verify UC type and approve processing."
            )
        
        logger.debug(
            f"Action policy resolved: action={action.value}, "
            f"confidence={confidence_score:.1%}, band={confidence_band}, uc={uc_type}"
        )
        
        return ActionPolicy(
            action=action,
            confidence_score=confidence_score,
            confidence_band=confidence_band,
            reasoning=reasoning,
            guidance=guidance,
        )
    
    def _get_confidence_band(self, confidence_score: float) -> str:
        """Get human-readable confidence band name"""
        if confidence_score >= self.high_threshold:
            return "HIGH"
        elif confidence_score >= self.medium_threshold:
            return "MEDIUM"
        else:
            return "LOW"
    
    def get_thresholds(self) -> dict:
        """Get current threshold configuration"""
        return {
            "high_threshold": self.high_threshold,
            "medium_threshold": self.medium_threshold,
        }


# ============================================================================
# GLOBAL POLICY INSTANCE
# ============================================================================

# Global singleton policy service with default thresholds
_global_policy_service: Optional[ConfidencePolicyService] = None


def get_confidence_policy() -> ConfidencePolicyService:
    """
    Get global confidence policy service.
    
    EN: Returns singleton instance with default thresholds.
    VI: Trả về instance singleton với ngưỡng mặc định.
    
    Returns:
        ConfidencePolicyService instance
    """
    global _global_policy_service
    if _global_policy_service is None:
        _global_policy_service = ConfidencePolicyService()
    return _global_policy_service


def reset_confidence_policy():
    """
    Reset global confidence policy (for testing).
    
    EN: Clears singleton instance to allow reconfiguration.
    VI: Xóa instance singleton để cho phép cấu hình lại.
    """
    global _global_policy_service
    _global_policy_service = None
    logger.warning("Global confidence policy reset (test environment)")
