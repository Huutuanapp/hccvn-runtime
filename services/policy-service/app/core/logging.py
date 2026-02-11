# ============================================
# File: hccvn-runtime/services/policy-service/app/core/logging.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): json, logging, sys, datetime, typing, app.core.config
# Imports (VI): json, logging, sys, datetime, typing, app.core.config
# Functions (EN): get_logger
# Functions (VI): get_logger
# Classes (EN): JsonFormatter
# Classes (VI): JsonFormatter
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/policy-service/app/core/logging.py
"""
Structured JSON Logging (Operational Only)
"""
import json, logging, sys
from datetime import datetime
from typing import Any, Dict
from app.core.config import get_settings

class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        s = get_settings()
        log: Dict[str, Any] = {
            "timestamp": datetime.utcnow().isoformat(timespec="milliseconds") + "Z",
            "level": record.levelname,
            "logger": record.name,
            "service": s.APP_NAME,
            "env": s.ENV,
            "version": s.APP_VERSION,
            "message": record.getMessage(),
        }
        trace_id = getattr(record, "trace_id", None)
        if trace_id:
            log["trace_id"] = trace_id
        if record.exc_info:
            log["exception"] = self.formatException(record.exc_info)
        return json.dumps(log, ensure_ascii=False)

def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    h = logging.StreamHandler(sys.stdout)
    h.setFormatter(JsonFormatter())
    logger.addHandler(h)
    logger.propagate = False
    return logger