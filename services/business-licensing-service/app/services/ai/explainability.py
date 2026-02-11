# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/ai/explainability.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, datetime, logging, json, app.services.ai.flow_router, app.core.audit_logger
# Imports (VI): typing, datetime, logging, json, app.services.ai.flow_router, app.core.audit_logger
# Functions (EN): get_explainability_service
# Functions (VI): get_explainability_service
# Classes (EN): ExplainabilityService, AIDecisionExplanation
# Classes (VI): ExplainabilityService, AIDecisionExplanation
# Variables (EN): logger
# Variables (VI): logger
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/services/ai/explainability.py
Purpose: AI Decision Explainability - Attach explanations to API responses
EN: Service to generate and attach AI decision explanations to API responses
VI: Dịch vụ để tạo và đính kèm giải thích quyết định AI vào phản hồi API

PHASE 13 - AUDIT EXPLAINABILITY:
- Attach AI decision explanation to API responses
- Log decision via existing audit_logger
- Explain why specific UC was selected
- Show confidence and reasoning factors
"""

from typing import Dict, Any, Optional, List
from datetime import datetime, timezone
import logging
import json

from app.services.ai.flow_router import FlowDecision, UCType, ConfidenceLevel
from app.core.audit_logger import audit_logger, AuditEventType

logger = logging.getLogger(__name__)


# ============================================================================
# EXPLAINABILITY SERVICE
# ============================================================================

class ExplainabilityService:
    """
    Service to attach AI decision explanations to API responses.
    
    EN: Generates human-readable explanations of UC detection decisions and
        logs them via audit_logger for compliance tracking.
    VI: Tạo giải thích có thể đọc được của các quyết định phát hiện UC.
    """
    
    @staticmethod
    def attach_explanation_to_response(
        response_data: Dict[str, Any],
        flow_decision: FlowDecision,
        user_id: Optional[str] = None,
        request_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Attach AI decision explanation to API response.
        
        EN: Adds ai_decision field to response with explanation of UC selection.
        VI: Thêm trường ai_decision vào phản hồi với giải thích.
        
        Args:
            response_data: Original API response data
            flow_decision: FlowDecision from flow_router
            user_id: Optional user ID for audit logging
            request_id: Optional trace/request ID
        
        Returns:
            Response with ai_decision explanation attached
        """
        
        explanation = ExplainabilityService.generate_explanation(flow_decision)
        
        response_data["ai_decision"] = explanation.to_dict()
        
        # Log via audit_logger
        ExplainabilityService.log_decision(
            flow_decision=flow_decision,
            user_id=user_id,
            request_id=request_id,
        )
        
        logger.info(
            f"Attached AI decision explanation to response",
            extra={
                "selected_uc": flow_decision.selected_uc.value,
                "confidence": flow_decision.confidence.value,
                "user_id": user_id,
                "request_id": request_id,
            }
        )
        
        return response_data
    
    @staticmethod
    def generate_explanation(flow_decision: FlowDecision) -> 'AIDecisionExplanation':
        """
        Generate human-readable explanation of UC selection.
        
        Args:
            flow_decision: FlowDecision from flow_router
        
        Returns:
            AIDecisionExplanation object with human-readable text
        """
        
        # Generate confidence label
        confidence_label = ExplainabilityService._confidence_to_label(flow_decision.confidence)
        
        # Generate reason text
        reason_text = ExplainabilityService._generate_reason_text(
            flow_decision.selected_uc,
            flow_decision.reasons,
            flow_decision.detected_fields,
        )
        
        # Generate override text if applicable
        override_text = None
        if flow_decision.user_override_applied:
            override_text = f"(User rule override applied: {flow_decision.override_reason})"
        
        return AIDecisionExplanation(
            selected_uc=flow_decision.selected_uc.value,
            confidence_level=confidence_label,
            confidence_score=flow_decision.confidence_score,
            reasoning=reason_text,
            detected_fields=flow_decision.detected_fields,
            user_override_applied=flow_decision.user_override_applied,
            override_reason=override_text,
        )
    
    @staticmethod
    def _confidence_to_label(confidence: ConfidenceLevel) -> str:
        """Convert ConfidenceLevel enum to human-readable label"""
        labels = {
            ConfidenceLevel.VERY_HIGH: "Very High (95-100%)",
            ConfidenceLevel.HIGH: "High (80-95%)",
            ConfidenceLevel.MEDIUM: "Medium (60-80%)",
            ConfidenceLevel.LOW: "Low (40-60%)",
            ConfidenceLevel.VERY_LOW: "Very Low (0-40%)",
        }
        return labels.get(confidence, "Unknown")
    
    @staticmethod
    def _generate_reason_text(
        uc_type: UCType,
        reasons: List[str],
        detected_fields: Dict[str, Any],
    ) -> str:
        """
        Generate human-readable reason text for UC selection.
        
        EN: Explains why this UC was selected based on detected fields.
        VI: Giải thích tại sao UC này được chọn dựa trên các trường phát hiện.
        """
        
        uc_descriptions = {
            UCType.UC_01_REGISTRATION: "New Business Registration (UC-01)",
            UCType.UC_02_AMENDMENT: "Business Information Amendment (UC-02)",
            UCType.UC_03_TERMINATION: "Business Termination (UC-03)",
            UCType.UC_04_AUTHORIZATION: "Legal Representative Authorization (UC-04)",
            UCType.UC_05_BUSINESS_LINES: "Business Line Changes (UC-05)",
        }
        
        uc_description = uc_descriptions.get(uc_type, "Unknown UC")
        
        # Build reason text
        reason_lines = [f"Routed to: {uc_description}"]
        reason_lines.extend([f"  • {reason}" for reason in reasons])
        
        if detected_fields:
            reason_lines.append("\nDetected fields:")
            for field, value in detected_fields.items():
                if isinstance(value, (list, dict)):
                    reason_lines.append(f"  • {field}: {json.dumps(value, indent=2)}")
                else:
                    reason_lines.append(f"  • {field}: {value}")
        
        return "\n".join(reason_lines)
    
    @staticmethod
    def log_decision(
        flow_decision: FlowDecision,
        user_id: Optional[str] = None,
        request_id: Optional[str] = None,
    ) -> None:
        """
        Log AI decision via existing audit_logger.
        
        EN: Records UC selection decision for compliance tracking.
        VI: Ghi lại quyết định lựa chọn UC để theo dõi tuân thủ.
        
        Args:
            flow_decision: FlowDecision to log
            user_id: Optional user ID
            request_id: Optional request ID
        """
        
        try:
            # Prepare audit log data
            audit_data = {
                "selected_uc": flow_decision.selected_uc.value,
                "confidence": flow_decision.confidence.value,
                "confidence_score": flow_decision.confidence_score,
                "reasons": flow_decision.reasons,
                "detected_fields": flow_decision.detected_fields,
                "user_override_applied": flow_decision.user_override_applied,
                "override_reason": flow_decision.override_reason,
            }
            
            # Log via audit_logger
            audit_logger.log_event(
                event_type=AuditEventType.PROCEDURE_CREATED,
                actor_id=user_id or "system",
                action="AI_FLOW_ROUTING",
                details=audit_data,
                trace_id=request_id,
            )
            
            logger.info(
                f"Logged AI decision to audit_logger",
                extra={
                    "selected_uc": flow_decision.selected_uc.value,
                    "user_id": user_id,
                    "request_id": request_id,
                }
            )
        except Exception as e:
            logger.error(
                f"Failed to log AI decision: {str(e)}",
                extra={"error": str(e), "selected_uc": flow_decision.selected_uc.value}
            )


# ============================================================================
# DATA CLASS FOR RESPONSE ATTACHMENT
# ============================================================================

class AIDecisionExplanation:
    """
    AI decision explanation to attach to API response.
    
    EN: Contains explanation of UC selection for API consumers to understand
        why their request was routed to specific UC.
    VI: Chứa giải thích về lựa chọn UC để người tiêu dùng API hiểu.
    """
    
    def __init__(
        self,
        selected_uc: str,
        confidence_level: str,
        confidence_score: float,
        reasoning: str,
        detected_fields: Dict[str, Any],
        user_override_applied: bool = False,
        override_reason: Optional[str] = None,
    ):
        self.selected_uc = selected_uc
        self.confidence_level = confidence_level
        self.confidence_score = confidence_score
        self.reasoning = reasoning
        self.detected_fields = detected_fields
        self.user_override_applied = user_override_applied
        self.override_reason = override_reason
        self.timestamp = datetime.now(timezone.utc)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return {
            "selected_uc": self.selected_uc,
            "confidence_level": self.confidence_level,
            "confidence_score": self.confidence_score,
            "reasoning": self.reasoning,
            "detected_fields": self.detected_fields,
            "user_override_applied": self.user_override_applied,
            "override_reason": self.override_reason,
            "timestamp": self.timestamp.isoformat(),
        }


# ============================================================================
# DEPENDENCY INJECTION
# ============================================================================

def get_explainability_service() -> ExplainabilityService:
    """
    Dependency injection function for ExplainabilityService.
    
    EN: Provides ExplainabilityService instance
    VI: Cung cấp phiên bản ExplainabilityService
    """
    return ExplainabilityService()

