# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/ai/advisors/__init__.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): app.services.ai.advisors.base_advisor, app.services.ai.advisors.rule_advisor, app.services.ai.advisors.llm_advisor
# Imports (VI): app.services.ai.advisors.base_advisor, app.services.ai.advisors.rule_advisor, app.services.ai.advisors.llm_advisor
# Functions (EN): none
# Functions (VI): none
# Classes (EN): none
# Classes (VI): none
# Variables (EN): __all__
# Variables (VI): __all__
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/services/ai/advisors/__init__.py
Purpose: AI Advisor module - NON-OVERRIDING advisory system
EN: Provides supplementary advice for WARN/ESCALATE decisions (never overrides)
VI: Cung cấp lời khuyên bổ sung cho quyết định WARN/ESCALATE (không bao giờ ghi đè)

PHASE 5.4 - AI ADVISOR (NON-OVERRIDING):
- Advisory output only - never overrides UC, confidence, or action
- Deterministic RuleAdvisor by default
- Optional LLMAdvisor (OFF by default)
- Only runs for WARN / ESCALATE decisions
"""

from app.services.ai.advisors.base_advisor import BaseAdvisor, AdvisoryOutput
from app.services.ai.advisors.rule_advisor import RuleAdvisor
from app.services.ai.advisors.llm_advisor import LLMAdvisor, get_llm_advisor

__all__ = [
    "BaseAdvisor",
    "AdvisoryOutput",
    "RuleAdvisor",
    "LLMAdvisor",
    "get_llm_advisor",
]

