# ============================================
# File: hccvn-runtime/services/gateway-service/app/core/telemetry.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, fastapi, app.core.utils.trace
# Imports (VI): typing, fastapi, app.core.utils.trace
# Functions (EN): extract_trace_id, get_trace_context
# Functions (VI): extract_trace_id, get_trace_context
# Classes (EN): none
# Classes (VI): none
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/gateway-service/app/core/telemetry.py
"""
Gateway Telemetry Utilities (Thin & Vendor-agnostic)

Purpose (EN):
- Provide minimal trace context for gateway-service.
- Enable trace ↔ log correlation.
- Passive OpenTelemetry support (if present).

Purpose (VI):
- Cung cấp trace context tối thiểu cho gateway-service.
- Liên kết trace ↔ log.
- Hỗ trợ OpenTelemetry theo kiểu thụ động (nếu có).
"""

from typing import Dict, Optional

from fastapi import Request

from app.core.utils.trace import TRACE_HEADER


def extract_trace_id(request: Request) -> Optional[str]:
    """
    EN:
    Extract trace_id from request (header or state).

    VI:
    Trích xuất trace_id từ request (header hoặc state).
    """
    # Priority: request.state (set by governance) → header
    trace_id = getattr(request.state, "trace_id", None)
    if trace_id:
        return trace_id

    return request.headers.get(TRACE_HEADER)


def get_trace_context(
    *,
    trace_id: Optional[str] = None,
) -> Dict[str, str]:
    """
    EN:
    Return minimal trace context for logging correlation.

    VI:
    Trả về trace context tối thiểu để gắn vào log.
    """
    if not trace_id:
        return {}

    return {"trace_id": trace_id}
