# ============================================
# File: hccvn-runtime/tools/guardrails/check_policy_boundaries.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): sys, pathlib, re
# Imports (VI): sys, pathlib, re
# Functions (EN): main
# Functions (VI): main
# Classes (EN): none
# Classes (VI): none
# Variables (EN): FORBIDDEN_PATTERNS
# Variables (VI): FORBIDDEN_PATTERNS
# ============================================
# File Path: tools/guardrails/check_policy_boundaries.py
"""
Guardrail: Policy-service Boundary

EN:
- Policy-service must be stateless.
- No DB, no audit write, no gateway logic.

VI:
- Policy-service phải stateless.
- Cấm DB, cấm ghi audit, cấm logic gateway.
"""

import sys
import pathlib
import re

FORBIDDEN_PATTERNS = [
    r"sqlalchemy",
    r"psycopg",
    r"asyncpg",
    r"audit",
    r"emit_audit",
    r"INSERT",
    r"UPDATE",
    r"DELETE",
]

def main() -> None:
    errors = []

    for path in pathlib.Path("services/policy-service").rglob("*.py"):
        text = path.read_text(encoding="utf-8", errors="ignore")

        for pattern in FORBIDDEN_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                errors.append(
                    f"{path}: forbidden pattern '{pattern}' in policy-service"
                )

    if errors:
        print("❌ Policy-service architecture violation detected:")
        for err in errors:
            print("  -", err)
        sys.exit(1)

if __name__ == "__main__":
    main()