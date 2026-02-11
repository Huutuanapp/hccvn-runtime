# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/ai/flow_router.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, enum, dataclasses, datetime, logging, app.services.ai.confidence_policy, app.services.ai.audit_trace, app.services.ai.rules.rule_version, app.services.ai.advisors.rule_advisor
# Imports (VI): typing, enum, dataclasses, datetime, logging, app.services.ai.confidence_policy, app.services.ai.audit_trace, app.services.ai.rules.rule_version, app.services.ai.advisors.rule_advisor
# Functions (EN): get_flow_router
# Functions (VI): get_flow_router
# Classes (EN): UCType, ConfidenceLevel, FlowDecision, FlowRouter
# Classes (VI): UCType, ConfidenceLevel, FlowDecision, FlowRouter
# Variables (EN): logger
# Variables (VI): logger
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/services/ai/flow_router.py
Purpose: AI-powered Use Case (UC) Flow Router - Deterministic UC detection
EN: Route incoming requests to appropriate UC workflow (UC-01, UC-02, UC-03, UC-04, UC-05)
VI: Định tuyến các yêu cầu đến UC làm việc phù hợp dựa trên nội dung yêu cầu

PHASE 13 - AI FLOW ROUTING:
- Deterministic UC detection (no LLM, rule-based only)
- Detect UC from request fields: registration_id, amendment_fields, termination_reason, etc.
- Return FlowDecision with selected UC, confidence score, and explanation
- Support user-taught workflow overrides (with legal constraints)
"""

from typing import Optional, Dict, List, Any, Type
from enum import Enum
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import logging

from app.services.ai.confidence_policy import DecisionAction, get_confidence_policy
from app.services.ai.audit_trace import DecisionTrace, get_audit_logger
from app.services.ai.rules.rule_version import get_latest_version
from app.services.ai.advisors.rule_advisor import get_rule_advisor

logger = logging.getLogger(__name__)


# ============================================================================
# ENUMS
# ============================================================================

class UCType(str, Enum):
    """Use Case type enumeration"""
    UC_01_REGISTRATION = "UC-01"        # New business registration
    UC_02_AMENDMENT = "UC-02"           # Business information amendment
    UC_03_TERMINATION = "UC-03"         # Business termination/dissolution
    UC_04_AUTHORIZATION = "UC-04"       # Legal representative authorization
    UC_05_BUSINESS_LINES = "UC-05"      # Business line changes
    UC_REVIEW_REQUIRED = "UC-REVIEW"    # Manual review required (low confidence fallback)


class ConfidenceLevel(str, Enum):
    """Confidence score levels for UC detection"""
    VERY_HIGH = "VERY_HIGH"    # 95-100%: Unambiguous detection
    HIGH = "HIGH"              # 80-95%: Strong signal detected
    MEDIUM = "MEDIUM"          # 60-80%: Moderate confidence
    LOW = "LOW"                # 40-60%: Weak signal detected
    VERY_LOW = "VERY_LOW"      # 0-40%: Ambiguous or missing signals


# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class FlowDecision:
    """
    AI decision for routing request to appropriate UC.
    
    EN: Contains selected UC, confidence level, action, and reasoning
    VI: Chứa UC được chọn, mức độ tự tin, hành động, và lý do giải thích
    
    PHASE 5.2 ADDITIONS:
    - action: DecisionAction (AUTO/WARN/ESCALATE) based on confidence
    - action_guidance: Guidance for action handling
   
    PHASE 5.4 ADDITIONS:
    - advisory: AdvisoryOutput (optional, only for WARN/ESCALATE)
    """
    selected_uc: UCType
    confidence: ConfidenceLevel
    confidence_score: float  # 0.0-1.0
    reasons: List[str]       # List of decision factors
    detected_fields: Dict[str, Any]  # Fields that influenced decision
    action: Optional[DecisionAction] = None  # AUTO/WARN/ESCALATE (Phase 5.2)
    action_guidance: Optional[str] = None    # Action handling guidance (Phase 5.2)
    advisory: Optional[Dict[str, Any]] = None  # Advisory output (Phase 5.4)
    user_override_applied: bool = False  # True if user rule overrode automatic detection
    override_reason: Optional[str] = None
    timestamp: datetime = None
    
    def __post_init__(self):
        """Set timestamp and resolve action if not provided"""
        if self.timestamp is None:
            self.timestamp = datetime.now(timezone.utc)
        
        # PHASE 5.2: Auto-resolve action from confidence if not set
        if self.action is None:
            policy_service = get_confidence_policy()
            action_policy = policy_service.resolve_action_policy(
                self.confidence_score,
                uc_type=self.selected_uc.value
            )
            self.action = action_policy.action
            self.action_guidance = action_policy.guidance
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            "selected_uc": self.selected_uc.value,
            "confidence": self.confidence.value,
            "confidence_score": self.confidence_score,
            "reasons": self.reasons,
            "detected_fields": self.detected_fields,
            "action": self.action.value if self.action else None,  # Phase 5.2
            "action_guidance": self.action_guidance,  # Phase 5.2
               "advisory": self.advisory,  # Phase 5.4
            "user_override_applied": self.user_override_applied,
            "override_reason": self.override_reason,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
        }


# ============================================================================
# FLOW ROUTER
# ============================================================================

class FlowRouter:
    """
    Deterministic Use Case Flow Router.
    
    EN: Routes API requests to appropriate UC workflow based on request content.
        No LLM calls - pure rule-based detection.
    VI: Định tuyến các yêu cầu API đến UC phù hợp dựa trên nội dung yêu cầu.
        Không có cuộc gọi LLM - chỉ dò tìm dựa trên quy tắc.
    
    Rules (in priority order):
    1. If registration_id is missing → UC-01 (Registration)
    2. If registration_id + amendment_fields (e.g., charter_capital_change) → UC-02 (Amendment)
    3. If termination_reason present → UC-03 (Termination)
    4. If authorization_scope present → UC-04 (Authorization)
    5. If business_line_changes present → UC-05 (Business Lines)
    """
    
    # Amendment field indicators for UC-02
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
    
    # Termination reason indicators for UC-03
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
    
    # Authorization scope indicators for UC-04
    AUTHORIZATION_SCOPES = {
        "FULL_AUTHORITY",
        "LIMITED_AUTHORITY",
        "SPECIFIC_TRANSACTION",
        "AMENDMENT_AUTHORITY",
        "BORROWING_AUTHORITY",
        "PROPERTY_DISPOSAL",
    }
    
    # Business line change indicators for UC-05
    BUSINESS_LINE_INDICATORS = {
        "business_line_changes",
        "new_business_lines",
        "removed_business_lines",
        "business_line_modifications",
    }
    
    def __init__(self):
        """Initialize flow router"""
        logger.info("Initialized FlowRouter")
    
    def detect_uc(
        self,
        request_data: Dict[str, Any],
        user_override: Optional['UserWorkflowRule'] = None,
    ) -> FlowDecision:
        """
        Detect Use Case type from request data.
        
        Args:
            request_data: API request payload (dict-like)
            user_override: Optional user-defined workflow rule override
        
        Returns:
            FlowDecision with selected UC and confidence
        
        EN: Uses deterministic rules to detect UC type. Applies user override
            if present and allowed by legal constraints.
        VI: Sử dụng quy tắc xác định để phát hiện loại UC. Áp dụng ghi đè người dùng
            nếu có và được phép bởi các ràng buộc pháp lý.
        """
        
        # Step 1: Automatic UC detection
        auto_decision = self._detect_uc_automatic(request_data)
        
        # Step 2: Apply user override if present
        if user_override:
            logger.info(
                f"User override rule found for UC {user_override.target_uc.value}",
                extra={"override_id": user_override.id, "user_id": user_override.user_id}
            )
            
            # Check if override is allowed
            if self._is_override_allowed(auto_decision.selected_uc, user_override):
                auto_decision.selected_uc = user_override.target_uc
                auto_decision.user_override_applied = True
                auto_decision.override_reason = f"User rule '{user_override.rule_name}' applied"
                auto_decision.confidence = ConfidenceLevel.MEDIUM  # Lower confidence when overridden
                auto_decision.confidence_score = 0.65
                logger.info(
                    f"User override applied: {auto_decision.selected_uc.value}",
                    extra={"user_id": user_override.user_id}
                )
            else:
                logger.warning(
                    f"User override NOT allowed (legal constraint violated)",
                    extra={"override_id": user_override.id, "reason": user_override.constraint}
                )
        
        # Step 3: PHASE 5.3 - Audit logging (append-only, immutable trace)
        self._log_decision_trace(auto_decision, request_data)
        
        # Step 4: PHASE 5.4 - AI Advisor (NON-OVERRIDING advisory only)
        self._provide_advisory(auto_decision)
       
        return auto_decision
    
    def _detect_uc_automatic(self, request_data: Dict[str, Any]) -> FlowDecision:
        """
        Automatically detect UC using deterministic rules.
        
        Returns FlowDecision with automatic detection (before user override).
        """
        reasons = []
        detected_fields = {}
        
        # Extract key fields for UC detection
        registration_id = request_data.get("registration_id") or request_data.get("id")
        termination_reason = request_data.get("termination_reason")
        authorization_scope = request_data.get("authorization_scope")
        business_line_changes = self._has_business_line_changes(request_data)
        amendment_fields = self._detect_amendment_fields(request_data)
        
        # Rule 1: UC-01 Detection (Registration)
        # Trigger: registration_id is missing (new registration)
        if not registration_id:
            reasons.append("registration_id is absent → New business registration")
            detected_fields["registration_id"] = "missing"
            return FlowDecision(
                selected_uc=UCType.UC_01_REGISTRATION,
                confidence=ConfidenceLevel.VERY_HIGH,
                confidence_score=0.98,
                reasons=reasons,
                detected_fields=detected_fields,
            )
        
        # Store detected registration_id
        detected_fields["registration_id"] = registration_id
        
        # Rule 2: UC-02 Detection (Amendment)
        # Trigger: registration_id present + amendment_fields detected
        if amendment_fields:
            reasons.append(f"registration_id present + amendment fields detected: {amendment_fields}")
            detected_fields["amendment_fields"] = amendment_fields
            return FlowDecision(
                selected_uc=UCType.UC_02_AMENDMENT,
                confidence=ConfidenceLevel.VERY_HIGH,
                confidence_score=0.97,
                reasons=reasons,
                detected_fields=detected_fields,
            )
        
        # Rule 3: UC-03 Detection (Termination)
        # Trigger: termination_reason present
        if termination_reason:
            reasons.append(f"termination_reason present: {termination_reason}")
            detected_fields["termination_reason"] = termination_reason
            return FlowDecision(
                selected_uc=UCType.UC_03_TERMINATION,
                confidence=ConfidenceLevel.VERY_HIGH,
                confidence_score=0.96,
                reasons=reasons,
                detected_fields=detected_fields,
            )
        
        # Rule 4: UC-04 Detection (Authorization)
        # Trigger: authorization_scope present
        if authorization_scope:
            reasons.append(f"authorization_scope present: {authorization_scope}")
            detected_fields["authorization_scope"] = authorization_scope
            return FlowDecision(
                selected_uc=UCType.UC_04_AUTHORIZATION,
                confidence=ConfidenceLevel.VERY_HIGH,
                confidence_score=0.95,
                reasons=reasons,
                detected_fields=detected_fields,
            )
        
        # Rule 5: UC-05 Detection (Business Lines)
        # Trigger: business_line_changes present
        if business_line_changes:
            reasons.append("business_line_changes detected")
            detected_fields["business_line_changes"] = business_line_changes
            return FlowDecision(
                selected_uc=UCType.UC_05_BUSINESS_LINES,
                confidence=ConfidenceLevel.VERY_HIGH,
                confidence_score=0.94,
                reasons=reasons,
                detected_fields=detected_fields,
            )
        
        # Default: If registration_id is present but no other markers → UC-02 (Amendment)
        # This handles cases where user is querying/updating without explicit markers
        reasons.append("registration_id present but no specific UC markers → Default to amendment query")
        return FlowDecision(
            selected_uc=UCType.UC_02_AMENDMENT,
            confidence=ConfidenceLevel.MEDIUM,
            confidence_score=0.65,
            reasons=reasons,
            detected_fields=detected_fields,
        )
    
    def _detect_amendment_fields(self, request_data: Dict[str, Any]) -> List[str]:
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
    
    def _is_override_allowed(self, auto_uc: UCType, override_rule: 'UserWorkflowRule') -> bool:
        """
        Check if user override is allowed by legal constraints.
        
        EN: Some UC transitions are not allowed (e.g., cannot override Registration with Amendment)
        VI: Một số chuyển đổi UC không được phép
        """
        # Legal constraint 1: Cannot override UC-01 Registration once created
        if auto_uc == UCType.UC_01_REGISTRATION:
            logger.warning("Cannot override UC-01 Registration (legal constraint)")
            return False
        
        # Legal constraint 2: Cannot use Authorization scope for Termination
        if (auto_uc == UCType.UC_03_TERMINATION and
            override_rule.target_uc == UCType.UC_04_AUTHORIZATION):
            logger.warning(
                "Cannot override Termination (UC-03) with Authorization (UC-04) - legal constraint"
            )
            return False
        
        # All other overrides are allowed
        return True
    
    def _log_decision_trace(self, decision: FlowDecision, request_data: Dict[str, Any]) -> None:
        """
        Log immutable decision trace for audit compliance.
        
        EN: Creates and logs immutable DecisionTrace after decision is made.
            Non-blocking - failures are logged but don't affect decision.
        VI: Tạo và ghi DecisionTrace bất biến sau khi quyết định được đưa ra.
            Không chặn - lỗi được ghi nhật ký nhưng không ảnh hưởng quyết định.
        
        PHASE 5.3 - DECISION TRACE & LEGAL AUDIT LOG:
        - Captures complete decision context for legal compliance
        - Immutable and tamper-resistant by design
        - Append-only audit trail
        
        Args:
            decision: FlowDecision to log
            request_data: Original request data for context
        """
        try:
            # Get current rule version
            rule_version = get_latest_version().value
            
            # Get confidence band from confidence policy
            policy_service = get_confidence_policy()
            confidence_band = policy_service._get_confidence_band(decision.confidence_score)
            
            # Extract request metadata (sanitized)
            request_metadata = {
                "has_registration_id": bool(request_data.get("registration_id")),
                "request_keys": list(request_data.keys())[:10],  # Limit to 10 keys
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
            
            # Create immutable trace
            trace = DecisionTrace.create(
                uc_type=decision.selected_uc.value,
                rule_version=rule_version,
                confidence_score=decision.confidence_score,
                confidence_band=confidence_band,
                decision_action=decision.action.value if decision.action else "UNKNOWN",
                detected_fields=decision.detected_fields,
                reasons=decision.reasons,
                user_override=decision.user_override_applied,
                override_reason=decision.override_reason,
                request_metadata=request_metadata
            )
            
            # Log to append-only audit log
            audit_logger = get_audit_logger()
            success = audit_logger.log_decision(trace)
            
            if success:
                logger.debug(f"Decision trace logged: trace_id={trace.trace_id}")
            else:
                logger.warning(f"Failed to log decision trace (non-blocking)")
                
        except Exception as e:
            # Non-blocking: Log error but don't fail decision
            logger.error(f"Error logging decision trace: {e}", exc_info=True)
    
    def _provide_advisory(self, decision: FlowDecision) -> None:
        """
        Provide AI advisory guidance for WARN/ESCALATE decisions (NON-OVERRIDING).

        EN: Runs advisory service if decision action is WARN or ESCALATE.
            Advisory output is added to decision but NEVER modifies UC, confidence, or action.
        VI: Chạy dịch vụ tư vấn nếu hành động quyết định là WARN hoặc ESCALATE.
            Đầu ra tư vấn được thêm vào quyết định nhưng KHÔNG BAO GIỜ sửa đổi UC, độ tin cậy, hoặc hành động.

        PHASE 5.4 - AI ADVISOR (NON-OVERRIDING):
        - Advisory output only - never overrides decisions
        - Only runs for WARN / ESCALATE actions
        - Non-blocking - failures don't affect routing

        CRITICAL DESIGN PRINCIPLE:
        --------------------------
        The advisor observes the decision and provides supplementary guidance,
        but it CANNOT and WILL NOT modify:
        - selected_uc (UC type remains unchanged)
        - confidence_score (confidence remains unchanged)
        - action (action remains unchanged)

        Args:
            decision: FlowDecision to provide advisory for (modified in-place)
        """
        try:
            # Get rule advisor (deterministic, enabled by default)
            rule_advisor = get_rule_advisor(enabled=True)

            # Get confidence band for advisory
            policy_service = get_confidence_policy()
            confidence_band = policy_service._get_confidence_band(decision.confidence_score)

            # Request advisory (only runs for WARN/ESCALATE)
            advisory_output = rule_advisor.advise(
                uc_type=decision.selected_uc.value,
                confidence_score=decision.confidence_score,
                confidence_band=confidence_band,
                decision_action=decision.action.value if decision.action else "UNKNOWN",
                detected_fields=decision.detected_fields,
                reasons=decision.reasons,
            )

            # Add advisory to decision (if advisor ran)
            if advisory_output:
                decision.advisory = advisory_output.to_dict()
                logger.info(
                    f"Advisory guidance provided for {decision.selected_uc.value} "
                    f"({decision.action.value}): {advisory_output.severity.value}"
                )
            else:
                logger.debug(
                    f"No advisory for {decision.selected_uc.value} "
                    f"({decision.action.value}) - advisor skipped"
                )

        except Exception as e:
            # Non-blocking: Log error but don't fail decision
            logger.error(f"Error providing advisory: {e}", exc_info=True)


# ============================================================================
# DEPENDENCY INJECTION
# ============================================================================

def get_flow_router() -> FlowRouter:
    """
    Dependency injection function for FlowRouter.
    
    EN: Provides singleton FlowRouter instance
    VI: Cung cấp phiên bản singleton FlowRouter
    """
    return FlowRouter()

