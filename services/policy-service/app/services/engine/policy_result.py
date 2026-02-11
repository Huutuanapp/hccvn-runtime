# ============================================
# File: hccvn-runtime/services/policy-service/app/services/engine/policy_result.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): dataclasses
# Imports (VI): dataclasses
# Functions (EN): none
# Functions (VI): none
# Classes (EN): PolicyResult
# Classes (VI): PolicyResult
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/policy-service/app/services/engine/policy_result.py
"""
Policy decision result.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class PolicyResult:
    decision: str          # "allow" | "deny"
    reason: str
    policy_version: str
