# ============================================
# File: hccvn-runtime/services/gateway-service/app/core/logging.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): json, logging, os, sys, uuid, datetime, typing, app.core.config
# Imports (VI): json, logging, os, sys, uuid, datetime, typing, app.core.config
# Functions (EN): get_logger, with_context, generate_request_id
# Functions (VI): get_logger, with_context, generate_request_id
# Classes (EN): JsonFormatter, ContextLogger
# Classes (VI): JsonFormatter, ContextLogger
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# =========================================================
# File Path: services/gateway-service/app/core/logging.py
# =========================================================
"""
Structured JSON Logging for Gateway Service

EN:
- Provide stateless, structured JSON logging.
- Used ONLY for operational logs (NOT audit, NOT policy).
- Designed for ELK / Loki / OpenTelemetry pipelines.
- Safe for high-throughput gateway runtime.

VI:
- Cung cấp logging JSON có cấu trúc cho gateway.
- CHỈ dùng cho log vận hành (KHÔNG audit, KHÔNG policy).
- Phù hợp ELK / Loki / OpenTelemetry.
- An toàn cho gateway tải cao.
"""

import json
import logging
import os
import sys
import uuid
from datetime import datetime
from typing import Any, Dict, Optional

# Import settings để gắn metadata service/env/version vào log
# EN: Used for service-level metadata
# VI: Dùng để gắn metadata của service vào log
from app.core.config import get_settings


# =========================================================
# JSON LOG FORMATTER
# =========================================================
class JsonFormatter(logging.Formatter):
    """
    EN:
    Stateless JSON formatter.
    Settings are loaded ONCE to avoid hot-path overhead.

    VI:
    Formatter JSON không trạng thái.
    Settings chỉ load 1 lần để tránh overhead khi log nhiều.
    """

    def __init__(self):
        super().__init__()
        self.settings = get_settings()

    def format(self, record: logging.LogRecord) -> str:
        """
        EN:
        Convert LogRecord into structured JSON string.

        VI:
        Chuyển LogRecord thành chuỗi JSON có cấu trúc.
        """
        now = datetime.utcnow().isoformat(timespec="milliseconds") + "Z"
        log: Dict[str, Any] = {
            "timestamp": now,
            "level": record.levelname,
            "logger": record.name,
            "service": self.settings.APP_NAME,
            "env": self.settings.ENV,
            "version": self.settings.APP_VERSION,
            "message": record.getMessage(),
        }

        # Optional contextual fields (trace, request, response)
        for field in ("trace_id", "request_id", "method", "path", "status_code"):
            value = getattr(record, field, None)
            if value is not None:
                log[field] = value

        # Exception stacktrace if present
        if record.exc_info:
            log["exception"] = self.formatException(record.exc_info)

        return json.dumps(log, ensure_ascii=False)


# =========================================================
# LOGGER FACTORY
# =========================================================
def get_logger(name: str) -> logging.Logger:
    """
    EN:
    Create or return a structured JSON logger.

    VI:
    Tạo hoặc lấy logger JSON có cấu trúc.
    """
    logger = logging.getLogger(name)

    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())

    logger.addHandler(handler)
    logger.propagate = False
    return logger


# =========================================================
# CONTEXT LOGGER (SAFE)
# =========================================================
class ContextLogger(logging.LoggerAdapter):
    """
    EN:
    Logger adapter that safely injects context per log record.

    VI:
    LoggerAdapter giúp gắn context cho từng log, không làm bẩn logger gốc.
    """

    def process(self, msg, kwargs):
        extra = kwargs.get("extra", {})
        kwargs["extra"] = {**self.extra, **extra}
        return msg, kwargs


def with_context(logger: logging.Logger, **context: Optional[Any]) -> ContextLogger:
    """
    EN:
    Create a context-bound logger (trace_id, method, path, ...).

    VI:
    Tạo logger gắn context (trace_id, method, path, ...).
    """
    return ContextLogger(logger, context)


def generate_request_id() -> str:
    """
    Generate a unique request ID using UUID.

    EN: Used for request tracing across services.
    VI: Dùng cho tracing request giữa các service.
    """
    deterministic_request_id = os.getenv("DETERMINISTIC_REQUEST_ID")
    return deterministic_request_id or str(uuid.uuid4())