# ============================================
# File: hccvn-runtime/services/policy-service/app/schemas/evaluate_response.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pydantic
# Imports (VI): pydantic
# Functions (EN): none
# Functions (VI): none
# Classes (EN): EvaluateResponse
# Classes (VI): EvaluateResponse
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/policy-service/app/schemas/evaluate_response.py
"""
Evaluate response schema.
"""
from pydantic import BaseModel

class EvaluateResponse(BaseModel):
    decision: str
    reason: str
    policy_version: str