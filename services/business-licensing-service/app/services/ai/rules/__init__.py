# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/ai/rules/__init__.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): app.services.ai.rules.rule_version, app.services.ai.rules.rule_registry, app.services.ai.rules.rule_v1_2024, app.services.ai.rules.rule_v2_2025
# Imports (VI): app.services.ai.rules.rule_version, app.services.ai.rules.rule_registry, app.services.ai.rules.rule_v1_2024, app.services.ai.rules.rule_v2_2025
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
File: services/business-licensing-service/app/services/ai/rules/__init__.py
Purpose: Rule versioning and governance module exports
EN: Central exports for rule versioning system
VI: Xuất trung tâm cho hệ thống phiên bản hóa quy tắc

PHASE 5.1 - RULE GOVERNANCE & VERSIONING:
- Rule versioning infrastructure
- Multiple rule versions (V1-2024, V2-2025+)
- Central rule registry for version management
- Production-grade rule abstraction
"""

from app.services.ai.rules.rule_version import (
    RuleVersion,
    RuleVersionInfo,
    KNOWN_RULE_VERSIONS,
    DEFAULT_RULE_VERSION,
    MINIMUM_RULE_VERSION,
    get_version_info,
    list_all_versions,
    list_active_versions,
    is_version_supported,
    get_latest_version,
    compare_versions,
)

from app.services.ai.rules.rule_registry import (
    RuleExplain,
    RuleSet,
    RuleRegistry,
    get_rule_registry,
    reset_rule_registry,
)

from app.services.ai.rules.rule_v1_2024 import RuleSetV1_2024

from app.services.ai.rules.rule_v2_2025 import RuleSetV2_2025


__all__ = [
    # Version management
    "RuleVersion",
    "RuleVersionInfo",
    "KNOWN_RULE_VERSIONS",
    "DEFAULT_RULE_VERSION",
    "MINIMUM_RULE_VERSION",
    "get_version_info",
    "list_all_versions",
    "list_active_versions",
    "is_version_supported",
    "get_latest_version",
    "compare_versions",
    # Registry and interface
    "RuleExplain",
    "RuleSet",
    "RuleRegistry",
    "get_rule_registry",
    "reset_rule_registry",
    # Rule implementations
    "RuleSetV1_2024",
    "RuleSetV2_2025",
]

