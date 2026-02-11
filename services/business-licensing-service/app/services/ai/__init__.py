# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/ai/__init__.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): app.services.ai.flow_router, app.services.ai.user_rules, app.services.ai.explainability
# Imports (VI): app.services.ai.flow_router, app.services.ai.user_rules, app.services.ai.explainability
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
AI Flow Router Module - UC Detection and Workflow Routing

This module provides deterministic UC (Use Case) detection and routing
for the business licensing service. It includes:

1. flow_router.py - FlowRouter class for automatic UC detection
2. user_rules.py - UserRulesService for user-defined overrides
3. explainability.py - ExplainabilityService for decision logging
"""

from app.services.ai.flow_router import FlowRouter, FlowDecision, UCType, ConfidenceLevel
from app.services.ai.user_rules import UserRulesService
from app.services.ai.explainability import ExplainabilityService, AIDecisionExplanation

__all__ = [
    "FlowRouter",
    "FlowDecision",
    "UCType",
    "ConfidenceLevel",
    "UserRulesService",
    "ExplainabilityService",
    "AIDecisionExplanation",
]

