# ============================================
# File: hccvn-runtime/services/gateway-service/app/api/explain_routes.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): httpx, fastapi, app.core.config
# Imports (VI): httpx, fastapi, app.core.config
# Functions (EN): explain_trace
# Functions (VI): explain_trace
# Classes (EN): none
# Classes (VI): none
# Variables (EN): router
# Variables (VI): router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/gateway-service/app/api/explain_routes.py
"""
Explainability Routes (Gateway Fan-in)

EN:
- Aggregate audit + policy + agent decisions by trace_id.
- Provide explainability timeline.

VI:
- Gom audit + policy + agent theo trace_id.
- Cung cấp timeline giải trình quyết định.
"""

import httpx
from fastapi import APIRouter, HTTPException

from app.core.config import get_settings

router = APIRouter(prefix="/api/explain", tags=["Explainability"])


@router.get("/{trace_id}")
async def explain_trace(trace_id: str):
    """
    EN: Explain decision flow by trace_id.
    VI: Giải trình luồng quyết định theo trace_id.
    """
    settings = get_settings()

    url = f"{settings.AUDIT_SERVICE_BASE_URL}/audits/trace/{trace_id}"
    last_err = None
    for attempt in range(2):
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                audit_resp = await client.get(url)
            audit_resp.raise_for_status()
            break
        except (httpx.RequestError, httpx.HTTPStatusError) as exc:
            last_err = exc
            if attempt == 0:
                continue
    else:
        raise HTTPException(
            status_code=502,
            detail="Failed to fetch audit data",
        ) from last_err

    return {
        "trace_id": trace_id,
        "audit_events": audit_resp.json(),
    }