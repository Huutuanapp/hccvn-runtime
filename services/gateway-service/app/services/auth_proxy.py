# ============================================
# File: hccvn-runtime/services/gateway-service/app/services/auth_proxy.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): httpx, fastapi, app.core.config, app.core.utils.trace
# Imports (VI): httpx, fastapi, app.core.config, app.core.utils.trace
# Functions (EN): forward_to_auth
# Functions (VI): forward_to_auth
# Classes (EN): none
# Classes (VI): none
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/gateway-service/app/services/auth_proxy.py
"""
Auth Service Proxy

EN:
- Thin HTTP proxy to auth-service.
- No auth logic here.

VI:
- Proxy HTTP mỏng tới auth-service.
- Không xử lý logic xác thực.
"""

import httpx
from fastapi import HTTPException, status

from app.core.config import get_settings
from app.core.utils.trace import TRACE_HEADER


async def forward_to_auth(
    path: str,
    method: str = "GET",
    payload: dict | None = None,
    trace_id: str | None = None,
):
    settings = get_settings()

    url = f"{settings.AUTH_BASE_URL}{path}"
    headers = {}
    if trace_id:
        headers[TRACE_HEADER] = trace_id

    last_err = None
    for attempt in range(2):
        try:
            async with httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT_SECONDS) as client:
                resp = await client.request(
                    method=method,
                    url=url,
                    json=payload,
                    headers=headers,
                )
            resp.raise_for_status()
            return resp.json()
        except (httpx.RequestError, httpx.HTTPStatusError) as exc:
            last_err = exc
            if attempt == 0:
                continue
    raise HTTPException(
        status_code=status.HTTP_502_BAD_GATEWAY,
        detail="Auth service unavailable",
    ) from last_err
