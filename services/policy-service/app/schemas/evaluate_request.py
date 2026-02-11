# ============================================
# File: hccvn-runtime/services/policy-service/app/schemas/evaluate_request.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pydantic, typing
# Imports (VI): pydantic, typing
# Functions (EN): none
# Functions (VI): none
# Classes (EN): Subject, EvaluateRequest
# Classes (VI): Subject, EvaluateRequest
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/policy-service/app/schemas/evaluate_request.py
"""
Evaluate request schema.
"""
from pydantic import BaseModel, Field
from typing import Dict, List

class Subject(BaseModel):
    user_id: str
    roles: List[str]

class EvaluateRequest(BaseModel):
    subject: Subject
    action: str
    resource: str
    attributes: Dict[str, str] = Field(default_factory=dict)
    trace_id: str | None = None