# ============================================
# File: hccvn-runtime/services/gateway-service/app/core/utils/trace.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): uuid, fastapi
# Imports (VI): uuid, fastapi
# Functions (EN): get_or_create_trace_id
# Functions (VI): get_or_create_trace_id
# Classes (EN): none
# Classes (VI): none
# Variables (EN): TRACE_HEADER
# Variables (VI): TRACE_HEADER
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/gateway-service/app/core/utils/trace.py

EN:
Trace ID utilities for end-to-end request tracing.

VI:
Tiện ích xử lý trace_id xuyên suốt hệ thống.
"""

import uuid
from fastapi import Request

TRACE_HEADER = "X-Trace-Id"


def get_or_create_trace_id(request: Request) -> str:
    """
    EN:
    Get trace_id from request header or generate a new one.

    VI:
    Lấy trace_id từ header hoặc sinh mới nếu chưa có.
    """
    return request.headers.get(TRACE_HEADER) or str(uuid.uuid4())
