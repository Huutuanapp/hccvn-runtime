# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/ai/advisors/llm_advisor.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, logging, app.services.ai.advisors.base_advisor
# Imports (VI): typing, logging, app.services.ai.advisors.base_advisor
# Functions (EN): get_llm_advisor, reset_llm_advisor
# Functions (VI): get_llm_advisor, reset_llm_advisor
# Classes (EN): LLMAdvisor
# Classes (VI): LLMAdvisor
# Variables (EN): logger, _global_llm_advisor
# Variables (VI): logger, _global_llm_advisor
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/services/ai/advisors/llm_advisor.py
Purpose: Optional LLM-Based Advisor (OFF by default)
EN: Provides LLM-based advisory guidance for WARN/ESCALATE decisions
VI: Cung cấp hướng dẫn tư vấn dựa trên LLM cho quyết định WARN/ESCALATE

PHASE 5.4 - AI ADVISOR (NON-OVERRIDING):
- Optional LLM advisor (default OFF)
- Advisory output only - never overrides decisions
- Requires explicit enablement and API configuration
"""

from typing import Dict, Any, List, Optional
import logging

from app.services.ai.advisors.base_advisor import (
    BaseAdvisor,
    AdvisoryOutput,
    AdvisorySeverity,
)

logger = logging.getLogger(__name__)


# ============================================================================
# LLM-BASED ADVISOR (OPTIONAL, OFF BY DEFAULT)
# ============================================================================

class LLMAdvisor(BaseAdvisor):
    """
    Optional LLM-based advisor for WARN/ESCALATE decisions.
    
    EN: Provides AI-powered advisory guidance using language models.
        OFF by default - requires explicit enablement.
    VI: Cung cấp hướng dẫn tư vấn được hỗ trợ bởi AI sử dụng mô hình ngôn ngữ.
        TẮT mặc định - yêu cầu bật rõ ràng.
    
    DESIGN PRINCIPLES:
    ------------------
    - Optional: OFF by default, requires explicit enablement
    - Non-overriding: Advisory only, never modifies decision
    - Fallback: Falls back to stub output if LLM unavailable
    - Non-blocking: Errors don't affect routing decision
    
    CRITICAL CONSTRAINT:
    --------------------
    This advisor is OPTIONAL and OFF by default because:
    1. Requires external LLM API (cost, latency, availability)
    2. Non-deterministic output (same input may produce different advice)
    3. Requires careful prompt engineering and testing
    4. Must comply with data privacy regulations
    
    For production use with real LLM:
    - Set enabled=True
    - Configure llm_endpoint, api_key
    - Implement LLM client call in provide_advice()
    - Add retry logic and error handling
    """
    
    def __init__(
        self,
        enabled: bool = False,  # OFF by default
        llm_endpoint: Optional[str] = None,
        api_key: Optional[str] = None,
        timeout: int = 5,
    ):
        """
        Initialize LLMAdvisor.
        
        Args:
            enabled: Whether advisor is enabled (default: False - OFF)
            llm_endpoint: LLM API endpoint (optional)
            api_key: API key for LLM service (optional)
            timeout: Request timeout in seconds (default: 5)
        """
        super().__init__(advisor_name="LLMAdvisor", enabled=enabled)
        
        self.llm_endpoint = llm_endpoint
        self.api_key = api_key
        self.timeout = timeout
        
        if enabled and not llm_endpoint:
            logger.warning(
                "LLMAdvisor enabled but no llm_endpoint configured - "
                "will use stub output"
            )
    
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
        Provide LLM-based advisory guidance.
        
        EN: Generates AI-powered recommendations (or stub if LLM unavailable).
        VI: Tạo đề xuất được hỗ trợ bởi AI (hoặc stub nếu LLM không khả dụng).
        
        STUB IMPLEMENTATION:
        --------------------
        This is a stub that returns deterministic output.
        To use real LLM:
        1. Implement LLM client call
        2. Add prompt engineering
        3. Add retry and error handling
        4. Add response parsing
        
        Args:
            uc_type: Selected Use Case
            confidence_score: Confidence level
            confidence_band: Confidence band
            decision_action: Decision action
            detected_fields: Detected fields
            reasons: Decision reasons
        
        Returns:
            AdvisoryOutput: Advisory guidance (stub or LLM-generated)
        """
        
        # STUB: Return deterministic output (no LLM call)
        logger.info(
            f"LLMAdvisor: Providing stub advice for {uc_type} ({decision_action})"
        )
        
        # Determine severity
        if decision_action == "ESCALATE":
            severity = AdvisorySeverity.CRITICAL
        else:
            severity = AdvisorySeverity.CAUTION
        
        # Stub recommendations
        recommendations = [
            f"EN: [LLM Stub] Review {uc_type} decision carefully | "
            f"VI: [LLM Stub] Xem xét quyết định {uc_type} cẩn thận",
            "EN: [LLM Stub] Consult with domain expert if uncertain | "
            "VI: [LLM Stub] Tham khảo ý kiến chuyên gia nếu không chắc chắn",
        ]
        
        # Stub warnings
        warnings = [
            f"EN: LLMAdvisor is in stub mode (confidence: {confidence_score:.2f}) | "
            f"VI: LLMAdvisor ở chế độ stub (tin cậy: {confidence_score:.2f})"
        ]
        
        # Stub context
        context = {
            "llm_mode": "STUB",
            "uc_type": uc_type,
            "confidence_score": confidence_score,
            "decision_action": decision_action,
        }
        
        confidence_note = (
            "EN: LLMAdvisor is in stub mode - configure llm_endpoint for real LLM advice | "
            "VI: LLMAdvisor ở chế độ stub - cấu hình llm_endpoint để có lời khuyên LLM thật"
        )
        
        return AdvisoryOutput(
            advisor_type="LLM_STUB",
            severity=severity,
            recommendations=recommendations,
            warnings=warnings,
            context=context,
            confidence_note=confidence_note,
            suggested_checks=[
                "Verify LLMAdvisor configuration",
                "Enable real LLM if needed for production",
            ],
            relevant_regulations=[],
        )
    
    def _call_llm_api(
        self,
        prompt: str,
    ) -> Optional[str]:
        """
        Call LLM API (STUB - NOT IMPLEMENTED).
        
        EN: Placeholder for real LLM API call.
        VI: Placeholder cho cuộc gọi LLM API thật.
        
        To implement:
        1. Use requests or httpx to call LLM endpoint
        2. Add authentication (api_key)
        3. Add timeout and retry logic
        4. Add response validation
        5. Add error handling
        
        Args:
            prompt: Prompt for LLM
        
        Returns:
            Optional[str]: LLM response or None if error
        """
        logger.warning("LLM API call not implemented - using stub")
        return None
    
    def _build_llm_prompt(
        self,
        uc_type: str,
        confidence_score: float,
        decision_action: str,
        detected_fields: Dict[str, Any],
        reasons: List[str],
    ) -> str:
        """
        Build prompt for LLM (STUB - NOT IMPLEMENTED).
        
        EN: Placeholder for prompt engineering.
        VI: Placeholder cho kỹ thuật prompt.
        
        To implement:
        1. Design prompt template
        2. Include decision context
        3. Specify output format
        4. Add examples (few-shot learning)
        5. Add safety constraints
        
        Args:
            uc_type: UC type
            confidence_score: Confidence
            decision_action: Action
            detected_fields: Fields
            reasons: Reasons
        
        Returns:
            str: LLM prompt
        """
        prompt = f"""
        You are an advisory AI for Vietnamese business licensing.
        
        Decision Context:
        - UC Type: {uc_type}
        - Confidence: {confidence_score}
        - Action: {decision_action}
        - Detected Fields: {detected_fields}
        - Reasons: {reasons}
        
        Provide advisory guidance (recommendations, warnings, checks).
        Output format: JSON
        """
        return prompt.strip()


# ============================================================================
# GLOBAL LLM ADVISOR SINGLETON
# ============================================================================

_global_llm_advisor: Optional[LLMAdvisor] = None


def get_llm_advisor(
    enabled: bool = False,  # OFF by default
    llm_endpoint: Optional[str] = None,
    api_key: Optional[str] = None,
) -> LLMAdvisor:
    """
    Get global LLMAdvisor singleton.
    
    EN: Returns shared LLM advisor instance (creates if not exists).
        OFF by default - requires explicit enablement.
    VI: Trả về instance advisor LLM dùng chung (tạo nếu chưa tồn tại).
        TẮT mặc định - yêu cầu bật rõ ràng.
    
    Args:
        enabled: Whether advisor is enabled (default: False)
        llm_endpoint: LLM API endpoint (optional)
        api_key: API key (optional)
    
    Returns:
        LLMAdvisor: Global singleton instance
    """
    global _global_llm_advisor
    
    if _global_llm_advisor is None:
        _global_llm_advisor = LLMAdvisor(
            enabled=enabled,
            llm_endpoint=llm_endpoint,
            api_key=api_key,
        )
        logger.info(f"Global LLMAdvisor created (enabled={enabled})")
    
    return _global_llm_advisor


def reset_llm_advisor() -> None:
    """
    Reset global LLM advisor (for testing only).
    
    EN: Clears global advisor singleton to allow reconfiguration.
    VI: Xóa advisor singleton để cho phép cấu hình lại.
    
    WARNING: Only use in tests, never in production.
    """
    global _global_llm_advisor
    _global_llm_advisor = None
    logger.warning("Global LLMAdvisor reset (testing only)")

