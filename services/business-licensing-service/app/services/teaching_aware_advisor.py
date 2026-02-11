# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/teaching_aware_advisor.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): dataclasses, typing, datetime, app.models.legal_governance
# Imports (VI): dataclasses, typing, datetime, app.models.legal_governance
# Functions (EN): get_teaching_aware_advisor
# Functions (VI): get_teaching_aware_advisor
# Classes (EN): TeachingContext, TeachingAwareAdvisor
# Classes (VI): TeachingContext, TeachingAwareAdvisor
# Variables (EN): _TEACHING_AWARE_ADVISOR
# Variables (VI): _TEACHING_AWARE_ADVISOR
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
Teaching-Aware AI Advisor
Trợ tư vấn AI Nhận thức Dạy dỗi

CRITICAL CONSTRAINT: Teachings are INFORMATIONAL ONLY.
They CANNOT override:
1. Law (legal references in teaching)
2. Rule engine decisions
3. Confidence thresholds
4. UC detection results

Teachings can ONLY:
- Provide additional context to AI Advisor
- Suggest alternative document acceptance
- Clarify procedure interpretation
- Mark deficiencies as potentially waivable (with human approval)

Legal basis: Luật Doanh nghiệp 2020, Luật Giao dịch điện tử 2005
"""

from dataclasses import dataclass
from typing import List, Optional, Dict
from datetime import datetime

from app.models.legal_governance import (
    UserTeaching,
    TeachingAssertion,
    get_approved_teachings_for_procedure,
)


@dataclass
class TeachingContext:
    """
    Context provided by teachings - for informational purposes only.
    
    AI Advisor uses this to provide better explanations, but does not
    use it to change decisions about UC detection, confidence, or rule engine output.
    """
    teaching_id: str
    teaching_title_vi: str
    teaching_title_en: str
    assertion_id: str
    condition_description_vi: str
    condition_description_en: str
    action_description_vi: str
    action_description_en: str
    potential_impact: str  # How this teaching might affect advice
    legal_basis: str  # Full citation
    recommended_by_role: str  # Who submitted this teaching
    approved_by: str  # Who approved it
    approved_at: datetime


class TeachingAwareAdvisor:
    """
    AI Advisor enhanced with teaching context.
    
    IMMUTABLE RULE: Teachings provide context, not decisions.
    Final decisions are made by:
    1. Rule engine (deterministic logic)
    2. Human HITL review (if needed)
    3. AI Advisor (only for explanation and context)
    
    Teachings can improve explanations but cannot change decisions.
    """
    
    def __init__(self):
        self.teaching_cache: Dict[str, List[TeachingContext]] = {}
    
    def get_teaching_context_for_procedure(
        self,
        procedure_code: str,
    ) -> List[TeachingContext]:
        """
        Get all approved teachings applicable to this procedure.
        
        Returns context objects for explanations, but these are
        INFORMATIONAL ONLY and cannot change decisions.
        """
        # Check cache
        if procedure_code in self.teaching_cache:
            return self.teaching_cache[procedure_code]
        
        # Get applicable teachings
        teachings = get_approved_teachings_for_procedure(procedure_code)
        
        contexts = []
        for teaching in teachings:
            for assertion in teaching.assertions:
                context = TeachingContext(
                    teaching_id=teaching.teaching_id,
                    teaching_title_vi=teaching.title_vi,
                    teaching_title_en=teaching.title_en,
                    assertion_id=assertion.assertion_id,
                    condition_description_vi=assertion.condition_description_vi,
                    condition_description_en=assertion.condition_description_en,
                    action_description_vi=assertion.action_description_vi,
                    action_description_en=assertion.action_description_en,
                    potential_impact=assertion.estimated_impact,
                    legal_basis="; ".join(
                        [ref.to_vietnamese_string() for ref in assertion.legal_references]
                    ),
                    recommended_by_role=teaching.submitted_by_role,
                    approved_by=teaching.approved_by or "PENDING",
                    approved_at=teaching.approved_at or datetime.now(),
                )
                contexts.append(context)
        
        # Cache result
        self.teaching_cache[procedure_code] = contexts
        return contexts
    
    def generate_advice_with_teaching_context(
        self,
        procedure_code: str,
        base_advice: str,  # Advice from rule engine
        confidence: float,  # Confidence from rule engine
    ) -> Dict:
        """
        Generate advice that includes teaching context (for explanation only).
        
        Structure:
        {
            "base_advice": "...",  # From rule engine (cannot be changed)
            "base_confidence": 0.95,  # From rule engine (cannot be changed)
            "teaching_context": [...],  # Additional context
            "explanation": "...",  # How teaching context relates
            "note": "Teaching context is informational only..."
        }
        """
        teaching_contexts = self.get_teaching_context_for_procedure(procedure_code)
        
        explanation = ""
        if teaching_contexts:
            explanation = (
                "Related teachings suggest:\n"
                + "\n".join(
                    [
                        f"- {ctx.condition_description_vi}: {ctx.action_description_vi}"
                        for ctx in teaching_contexts
                    ]
                )
            )
        
        return {
            "base_advice": base_advice,
            "base_confidence": confidence,
            "teaching_contexts": [
                {
                    "teaching_id": ctx.teaching_id,
                    "teaching_title_vi": ctx.teaching_title_vi,
                    "assertion": f"{ctx.condition_description_vi} => {ctx.action_description_vi}",
                    "legal_basis": ctx.legal_basis,
                    "approved_by": ctx.approved_by,
                    "approved_at": ctx.approved_at.isoformat(),
                }
                for ctx in teaching_contexts
            ],
            "explanation": explanation,
            "note": (
                "Teaching contexts are INFORMATIONAL ONLY. "
                "They provide additional guidance but DO NOT override: "
                "1) Applicable law, 2) Rule engine decisions, 3) Confidence thresholds, "
                "4) UC detection results. Final decisions are made by human review."
            ),
            "teaching_context_count": len(teaching_contexts),
        }
    
    def suggest_alternative_document_acceptance(
        self,
        procedure_code: str,
        requested_document_type: str,
        applicant_provided_document_type: str,
    ) -> Optional[Dict]:
        """
        Use teachings to suggest alternative document acceptance.
        
        Example: Teaching says "certified copy of CCCD acceptable instead of original CCCD"
        
        This is INFORMATIONAL - human must approve any deviation from requirements.
        """
        teaching_contexts = self.get_teaching_context_for_procedure(procedure_code)
        
        for context in teaching_contexts:
            # Look for teachings about document acceptance
            if "document" in context.condition_description_vi.lower():
                if "accept" in context.action_description_vi.lower():
                    return {
                        "suggestion": context.action_description_vi,
                        "legal_basis": context.legal_basis,
                        "teaching_id": context.teaching_id,
                        "teaching_title": context.teaching_title_vi,
                        "note": (
                            "This is a suggestion based on approved teaching. "
                            "Human review is required before accepting alternative document."
                        ),
                        "approved_by": context.approved_by,
                    }
        
        return None
    
    def identify_potentially_waivable_deficiencies(
        self,
        procedure_code: str,
        detected_deficiency_code: str,
    ) -> Optional[Dict]:
        """
        Use teachings to identify deficiencies that might be waivable.
        
        Example: Teaching says "CCCD can be waived if applicant is >70 years old"
        
        This is INFORMATIONAL - human must approve any waiver.
        """
        teaching_contexts = self.get_teaching_context_for_procedure(procedure_code)
        
        for context in teaching_contexts:
            if detected_deficiency_code in context.condition_description_vi:
                return {
                    "deficiency_code": detected_deficiency_code,
                    "potential_waiver_condition": context.condition_description_vi,
                    "waiver_action": context.action_description_vi,
                    "legal_basis": context.legal_basis,
                    "teaching_id": context.teaching_id,
                    "note": (
                        "This deficiency may be waivable under certain conditions "
                        "per approved teaching. Human review is required to approve waiver."
                    ),
                    "approved_by": context.approved_by,
                }
        
        return None
    
    def clarify_procedure_interpretation(
        self,
        procedure_code: str,
        ambiguous_requirement: str,
    ) -> Optional[str]:
        """
        Use teachings to clarify interpretation of ambiguous requirement.
        
        This is INFORMATIONAL for officer guidance.
        """
        teaching_contexts = self.get_teaching_context_for_procedure(procedure_code)
        
        for context in teaching_contexts:
            if ambiguous_requirement.lower() in context.condition_description_vi.lower():
                return (
                    f"Per approved teaching ({context.teaching_id}): "
                    f"{context.action_description_vi} "
                    f"[Legal basis: {context.legal_basis}]"
                )
        
        return None
    
    def clear_teaching_cache(self) -> None:
        """Clear cached teachings (call after new teaching approval)."""
        self.teaching_cache.clear()


# Singleton instance
_TEACHING_AWARE_ADVISOR: Optional[TeachingAwareAdvisor] = None


def get_teaching_aware_advisor() -> TeachingAwareAdvisor:
    """Get singleton teaching-aware advisor."""
    global _TEACHING_AWARE_ADVISOR
    if _TEACHING_AWARE_ADVISOR is None:
        _TEACHING_AWARE_ADVISOR = TeachingAwareAdvisor()
    return _TEACHING_AWARE_ADVISOR