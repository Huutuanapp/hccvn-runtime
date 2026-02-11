# ============================================
# File: hccvn-runtime/services/policy-service/app/services/loader/policy_loader.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): time, typing, app.core.config, app.services.loader.policy_store
# Imports (VI): time, typing, app.core.config, app.services.loader.policy_store
# Functions (EN): get_policies
# Functions (VI): get_policies
# Classes (EN): none
# Classes (VI): none
# Variables (EN): _CACHE
# Variables (VI): _CACHE
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/policy-service/app/services/loader/policy_loader.py
"""
Policy loader with TTL cache (hot-reload).
"""
import time
from typing import Dict, Any, Tuple
from app.core.config import get_settings
from app.services.loader.policy_store import load_policy_from_file

_CACHE: Tuple[Dict[str, Any], float] | None = None

async def get_policies() -> Tuple[Dict[str, Any], str]:
    global _CACHE
    s = get_settings()
    now = time.time()

    if _CACHE and now - _CACHE[1] < s.POLICY_CACHE_TTL_SECONDS:
        rules = _CACHE[0]
        return rules, rules.get("version", "unknown")

    rules = load_policy_from_file(s.POLICY_PATH)
    _CACHE = (rules, now)
    return rules, rules.get("version", "unknown")

