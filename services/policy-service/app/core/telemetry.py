# ============================================
# File: hccvn-runtime/services/policy-service/app/core/telemetry.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing
# Imports (VI): typing
# Functions (EN): get_trace_context
# Functions (VI): get_trace_context
# Classes (EN): none
# Classes (VI): none
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/policy-service/app/core/telemetry.py
"""
Trace helpers (vendor-agnostic).
"""
from typing import Dict, Optional

def get_trace_context(trace_id: Optional[str]) -> Dict[str, str]:
    return {"trace_id": trace_id} if trace_id else {}