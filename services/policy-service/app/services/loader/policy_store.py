# ============================================
# File: hccvn-runtime/services/policy-service/app/services/loader/policy_store.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): yaml, typing
# Imports (VI): yaml, typing
# Functions (EN): load_policy_from_file
# Functions (VI): load_policy_from_file
# Classes (EN): none
# Classes (VI): none
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/policy-service/app/services/loader/policy_store.py
"""
Policy store (file-based, pluggable).
"""
import yaml
from typing import Dict, Any

def load_policy_from_file(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)
