# ============================================
# File: hccvn-runtime/tools/guardrails/check_audit_immutability.py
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
# Variables (EN): FORBIDDEN_SQL
# Variables (VI): FORBIDDEN_SQL
# ============================================
# File Path: tools/guardrails/check_audit_immutability.py
"""
Guardrail: Audit-service Immutability

EN:
- Audit-service must be append-only.
- UPDATE / DELETE operations are forbidden.

VI:
- Audit-service phải bất biến.
- Cấm UPDATE / DELETE dưới mọi hình thức.
"""

import sys
import pathlib
import re

FORBIDDEN_SQL = [
    r"\bUPDATE\b",
    r"\bDELETE\b",
]

def main() -> None:
    errors = []

    for path in pathlib.Path("services/audit-service").rglob("*.py"):
        text = path.read_text(encoding="utf-8", errors="ignore")

        for pattern in FORBIDDEN_SQL:
            if re.search(pattern, text, re.IGNORECASE):
                errors.append(
                    f"{path}: forbidden mutable audit operation '{pattern}'"
                )

    if errors:
        print("❌ Audit-service immutability violation detected:")
        for err in errors:
            print("  -", err)
        sys.exit(1)

if __name__ == "__main__":
    main()