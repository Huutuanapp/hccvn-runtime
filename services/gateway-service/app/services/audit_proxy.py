# ============================================
# File: hccvn-runtime/services/gateway-service/app/services/audit_proxy.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): httpx, typing, app.core.config, app.core.logging, app.core.utils.trace
# Imports (VI): httpx, typing, app.core.config, app.core.logging, app.core.utils.trace
# Functions (EN): emit_audit_event
# Functions (VI): emit_audit_event
# Classes (EN): none
# Classes (VI): none
# Variables (EN): logger
# Variables (VI): logger
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/gateway-service/app/services/audit_proxy.py
"""
Audit Service Proxy (Gateway)

EN:
- Send immutable audit events to audit-service.
- Gateway NEVER writes audit storage directly.

VI:
- Gửi audit event bất biến tới audit-service.
- Gateway KHÔNG ghi audit trực tiếp.
"""

import httpx
from typing import Dict, Any

from app.core.config import get_settings
from app.core.logging import get_logger
from app.core.utils.trace import TRACE_HEADER

logger = get_logger("audit-proxy")


async def emit_audit_event(event: Dict[str, Any], trace_id: str | None = None) -> None:
    """
    EN: Fire-and-forget audit event emission.
    VI: Gửi audit event (không chặn luồng).
    """
    settings = get_settings()

    headers = {"Content-Type": "application/json"}
    if trace_id:
        headers[TRACE_HEADER] = trace_id

    # EN: Timeout configured via settings.REQUEST_TIMEOUT_SECONDS (default: 30s)
    # VI: Timeout được cấu hình qua settings.REQUEST_TIMEOUT_SECONDS (mặc định: 30s)
    try:
        async with httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT_SECONDS) as client:
            await client.post(
                f"{settings.AUDIT_SERVICE_BASE_URL}/audits/",
                json=event,
                headers=headers,
            )
    except Exception as exc:
        # IMPORTANT: audit failure MUST NOT block request
        logger.error(
            "audit_emit_failed",
            extra={
                "error": str(exc),
                "trace_id": trace_id,
            },
        )
