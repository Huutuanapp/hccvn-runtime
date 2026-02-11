# ============================================
# File: hccvn-runtime/services/agent-sandbox/app/core/policy_enforcer.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): none
# Imports (VI): none
# Functions (EN): enforce_write
# Functions (VI): enforce_write
# Classes (EN): none
# Classes (VI): none
# Variables (EN): ALLOWED_WRITE_PREFIXES
# Variables (VI): ALLOWED_WRITE_PREFIXES
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: policy_enforcer.py
EN: Enforce AGI read/propose/write boundaries
VI: Cưỡng chế ranh giới quyền AGI
"""

ALLOWED_WRITE_PREFIXES = ("/data", "/docs", "/generated")

def enforce_write(path: str):
    if not path.startswith(ALLOWED_WRITE_PREFIXES):
        raise PermissionError(f"AGI WRITE denied: {path}")