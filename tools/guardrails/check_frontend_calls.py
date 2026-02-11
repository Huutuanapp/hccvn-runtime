# ============================================
# File: hccvn-runtime/tools/guardrails/check_frontend_calls.py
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
# File Path: tools/guardrails/check_frontend_calls.py
"""
Guardrail: Frontend API Boundary

EN:
- Frontend must ONLY call Gateway API.
- Direct calls to audit / policy / service-internal APIs are forbidden.

VI:
- Frontend CHỈ được gọi Gateway.
- Cấm gọi trực tiếp audit / policy / service con.
"""

import sys
import pathlib
import re

FORBIDDEN_PATTERNS = [
    r"audit-service",
    r"policy-service",
    r"/audits",
    r"/policy",
    r"/evaluate",
]

def main() -> None:
    errors = []

    for path in pathlib.Path("frontend-web").rglob("*.ts*"):
        text = path.read_text(encoding="utf-8", errors="ignore")

        for pattern in FORBIDDEN_PATTERNS:
            if re.search(pattern, text):
                errors.append(
                    f"{path}: forbidden direct service call pattern '{pattern}'"
                )

    if errors:
        print("❌ Frontend architecture violation detected:")
        for err in errors:
            print("  -", err)
        sys.exit(1)

if __name__ == "__main__":
    main()