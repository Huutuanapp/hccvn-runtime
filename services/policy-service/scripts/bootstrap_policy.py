# ============================================
# File: hccvn-runtime/services/policy-service/scripts/bootstrap_policy.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): sys, logging, pathlib, yaml, app.services.engine.policy_engine, app.services.engine.policy_context
# Imports (VI): sys, logging, pathlib, yaml, app.services.engine.policy_engine, app.services.engine.policy_context
# Functions (EN): validate_policy_structure, dry_run, main
# Functions (VI): validate_policy_structure, dry_run, main
# Classes (EN): none
# Classes (VI): none
# Variables (EN): POLICY_PATH, logger
# Variables (VI): POLICY_PATH, logger
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/policy-service/scripts/bootstrap_policy.py
"""
Policy Bootstrap (Validate & Dry-Run Only)

EN:
- Validate policy YAML structure.
- Perform dry-run evaluation for sanity check.
- DOES NOT write DB.
- DOES NOT mutate runtime state.

VI:
- Kiểm tra tính hợp lệ của policy YAML.
- Chạy thử evaluate để kiểm tra logic.
- KHÔNG ghi DB.
- KHÔNG thay đổi trạng thái hệ thống.
"""

import sys
import logging
from pathlib import Path
import yaml

# Reuse policy-service engine
sys.path.append(str(Path(__file__).parent.parent))

from app.services.engine.policy_engine import PolicyEngine
from app.services.engine.policy_context import PolicyContext


POLICY_PATH = Path(__file__).parent.parent / "policies" / "default.yaml"
logger = logging.getLogger(__name__)


def validate_policy_structure(data: dict) -> None:
    if "version" not in data:
        raise ValueError("Policy missing required field: version")
    if "rules" not in data or not isinstance(data["rules"], list):
        raise ValueError("Policy missing required list: rules")

    for idx, rule in enumerate(data["rules"]):
        for field in ("resource", "actions", "roles"):
            if field not in rule:
                raise ValueError(f"Rule[{idx}] missing required field: {field}")


def dry_run(data: dict) -> None:
    engine = PolicyEngine(data, data.get("version", "unknown"))

    # Minimal dry-run context
    ctx = PolicyContext(
        user_id="dry-run-user",
        roles=["admin"],
        action="POST",
        resource="/api/route",
        attributes={"env": "production"},
    )

    result = engine.evaluate(ctx)

    logger.info("🔍 Dry-run evaluation result:")
    logger.info("  decision       = %s", result.decision)
    logger.info("  reason         = %s", result.reason)
    logger.info("  policy_version = %s", result.policy_version)


def main():
    logger.info("📄 Loading policy from: %s", POLICY_PATH)

    if not POLICY_PATH.exists():
        raise FileNotFoundError(f"Policy file not found: {POLICY_PATH}")

    with open(POLICY_PATH, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    validate_policy_structure(data)
    logger.info("✅ Policy structure validation passed")

    dry_run(data)
    logger.info("✅ Policy dry-run completed successfully")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
