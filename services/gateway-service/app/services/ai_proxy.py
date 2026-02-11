# ============================================
# File: hccvn-runtime/services/gateway-service/app/services/ai_proxy.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): httpx, fastapi, app.core.config, app.core.utils.trace
# Imports (VI): httpx, fastapi, app.core.config, app.core.utils.trace
# Functions (EN): forward_to_ai
# Functions (VI): forward_to_ai
# Classes (EN): none
# Classes (VI): none
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/gateway-service/app/services/ai_proxy.py
"""
AI Service Proxy

EN:
- Forward requests to AI service.
- Trace propagation only.

VI:
- Chuyển tiếp request tới AI service.
- Chỉ lan truyền trace_id.
"""

import httpx
from fastapi import HTTPException, status

from app.core.config import get_settings
from app.core.utils.trace import TRACE_HEADER


async def forward_to_ai(
    path: str,
    payload: dict,
    trace_id: str | None = None,
):
    settings = get_settings()

    url = f"{settings.AI_BASE_URL}{path}"
    headers = {}
    if trace_id:
        headers[TRACE_HEADER] = trace_id

    last_err = None
    for attempt in range(2):
        try:
            async with httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT_SECONDS) as client:
                resp = await client.post(url, json=payload, headers=headers)
            resp.raise_for_status()
            return resp.json()
        except (httpx.RequestError, httpx.HTTPStatusError) as exc:
            last_err = exc
            if attempt == 0:
                continue
    raise HTTPException(
        status_code=status.HTTP_502_BAD_GATEWAY,
        detail="AI service unavailable",
    ) from last_err
