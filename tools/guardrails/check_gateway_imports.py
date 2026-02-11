# ============================================
# File: hccvn-runtime/tools/guardrails/check_gateway_imports.py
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
# Variables (EN): FORBIDDEN_IMPORTS
# Variables (VI): FORBIDDEN_IMPORTS
# ============================================
# File Path: tools/guardrails/check_gateway_imports.py
"""
Guardrail: Gateway Boundary

EN:
- Gateway must remain stateless and DB-less.
- Any DB / ORM / SQL import is forbidden.

VI:
- Gateway phải mỏng, không DB.
- Cấm mọi import liên quan DB / ORM / SQL.
"""

import sys
import pathlib
import re

FORBIDDEN_IMPORTS = [
    r"sqlalchemy",
    r"psycopg",
    r"asyncpg",
    r"app\.db",
    r"alembic",
]

def main() -> None:
    errors = []

    for path in pathlib.Path("services/gateway-service").rglob("*.py"):
        text = path.read_text(encoding="utf-8", errors="ignore")

        for pattern in FORBIDDEN_IMPORTS:
            if re.search(pattern, text):
                errors.append(
                    f"{path}: forbidden DB-related import '{pattern}'"
                )

    if errors:
        print("❌ Gateway architecture violation detected:")
        for err in errors:
            print("  -", err)
        sys.exit(1)

if __name__ == "__main__":
    main()