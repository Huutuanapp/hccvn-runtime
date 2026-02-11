# ============================================
# File: hccvn-runtime/services/agent-sandbox/app/core/logging.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): logging, json, sys, datetime, typing
# Imports (VI): logging, json, sys, datetime, typing
# Functions (EN): get_logger
# Functions (VI): get_logger
# Classes (EN): JSONFormatter
# Classes (VI): JSONFormatter
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/agent-sandbox/app/core/logging.py

Purpose (EN):
Structured JSON logging for agent-sandbox service
Compatible with gateway service logging format

Purpose (VI):
Ghi nhật ký JSON có cấu trúc cho dịch vụ agent-sandbox
Tương thích với định dạng ghi nhật ký dịch vụ gateway
"""

import logging
import json
import sys
from datetime import datetime
from typing import Optional


class JSONFormatter(logging.Formatter):
    """
    EN: Format logs as JSON for structured logging
    VI: Định dạng nhật ký dưới dạng JSON để ghi nhật ký có cấu trúc
    """

    def format(self, record: logging.LogRecord) -> str:
        """
        EN: Convert log record to JSON string
        VI: Chuyển đổi bản ghi nhật ký thành chuỗi JSON
        """
        log_data = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }

        # EN: Add service name if available
        # VI: Thêm tên dịch vụ nếu có
        if hasattr(record, "service"):
            log_data["service"] = record.service

        # EN: Add exception info if present
        # VI: Thêm thông tin ngoại lệ nếu có
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_data)


def get_logger(name: str) -> logging.Logger:
    """
    EN: Get a configured logger instance
    VI: Lấy thể hiện logger được cấu hình
    """
    logger = logging.getLogger(name)

    # EN: Only configure if not already configured
    # VI: Chỉ cấu hình nếu chưa được cấu hình
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JSONFormatter())
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)

    return logger