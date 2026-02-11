# ============================================
# File: hccvn-runtime/services/policy-service/app/services/engine/policy_context.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): dataclasses, typing
# Imports (VI): dataclasses, typing
# Functions (EN): none
# Functions (VI): none
# Classes (EN): PolicyContext
# Classes (VI): PolicyContext
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/policy-service/app/services/engine/policy_context.py
"""
Normalized policy context.
"""
from dataclasses import dataclass
from typing import Dict, List

@dataclass(frozen=True)
class PolicyContext:
    user_id: str
    roles: List[str]
    action: str
    resource: str
    attributes: Dict[str, str]
