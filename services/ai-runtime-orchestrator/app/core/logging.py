# ============================================
# File: hccvn-runtime/services/ai-runtime-orchestrator/app/core/logging.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): structlog, sys, app.core.config
# Imports (VI): structlog, sys, app.core.config
# Functions (EN): setup_logging, get_logger
# Functions (VI): setup_logging, get_logger
# Classes (EN): none
# Classes (VI): none
# Variables (EN): settings
# Variables (VI): settings
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/ai-runtime-orchestrator/app/core/logging.py

EN: Structured logging for AI Runtime Orchestrator.
Uses structlog for JSON logging compatible with observability stacks.

VI: Ghi nhật ký có cấu trúc cho Bộ Điều Phối Thời Gian Chạy AI.
Sử dụng structlog cho ghi nhật ký JSON tương thích với các stack quan sát.

Status: PRODUCTION READY
Authority: docs/AI_AGENT_OBSERVABILITY_AND_AUDIT.md
"""

import structlog
import sys
from app.core.config import get_settings

settings = get_settings()


def setup_logging():
    """
    EN: Configure structured logging for the application.
    
    VI: Cấu hình ghi nhật ký có cấu trúc cho ứng dụng.
    """
    # EN: Log output format depends on environment
    # VI: Định dạng đầu ra nhật ký tùy thuộc vào môi trường
    if settings.ENV == "production":
        # EN: JSON format for production
        # VI: Định dạng JSON cho sản xuất
        processors = [
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.JSONRenderer(),
        ]
    else:
        # EN: Human-readable format for development
        # VI: Định dạng dễ đọc cho phát triển
        processors = [
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.dev.ConsoleRenderer(),
        ]
    
    structlog.configure(
        processors=processors,
        wrapper_class=structlog.make_filtering_bound_logger(int(settings.LOG_LEVEL)),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(file=sys.stdout),
    )


def get_logger(name: str):
    """
    EN: Get a logger instance with the given name.
    
    VI: Lấy phiên bản logger với tên đã cho.
    
    Args:
        name: Logger name (usually __name__)
    
    Returns:
        Structured logger instance
    """
    return structlog.get_logger(name).bind(
        service=settings.SERVICE_NAME,
        version=settings.SERVICE_VERSION,
        env=settings.ENV
    )