# ============================================
# File: hccvn-runtime/services/data-ingestion-service/app/services/audit.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): json, datetime, pathlib, typing
# Imports (VI): json, datetime, pathlib, typing
# Functions (EN): audit
# Functions (VI): audit
# Classes (EN): none
# Classes (VI): none
# Variables (EN): LOG_PATH
# Variables (VI): LOG_PATH
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Dict

LOG_PATH = Path("logs/ingestion_audit.log")
LOG_PATH.parent.mkdir(parents=True, exist_ok=True)


def audit(event: str, payload: Dict):
    entry = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "event": event,
        "data": payload,
    }
    with LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
