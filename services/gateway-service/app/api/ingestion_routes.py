# ============================================
# File: hccvn-runtime/services/gateway-service/app/api/ingestion_routes.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): httpx, fastapi, app.core.config, app.core.utils.trace
# Imports (VI): httpx, fastapi, app.core.config, app.core.utils.trace
# Functions (EN): get_metrics, get_health
# Functions (VI): get_metrics, get_health
# Classes (EN): none
# Classes (VI): none
# Variables (EN): router
# Variables (VI): router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/gateway-service/app/api/ingestion_routes.py
"""
Data Ingestion Proxy Routes

Purpose (EN):
- Proxy requests to data-ingestion-service (/metrics, /health, /api/v1/ingestion/*)
- Propagate trace IDs end-to-end
- Forward authentication headers

Purpose (VI):
- Proxy requests đến data-ingestion-service
- Lan truyền trace IDs toàn bộ
- Chuyển tiếp headers xác thực
"""

import httpx
from fastapi import APIRouter, Request, HTTPException, status
from app.core.config import get_settings
from app.core.utils.trace import get_or_create_trace_id, TRACE_HEADER

router = APIRouter(tags=["Ingestion"])

@router.get("/metrics", include_in_schema=False)
async def get_metrics(request: Request):
    """
    Proxy Prometheus metrics from data-ingestion-service
    """
    settings = get_settings()
    trace_id = get_or_create_trace_id(request)
    
    url = f"{settings.AI_BASE_URL}/metrics"
    headers = {TRACE_HEADER: trace_id}
    
    try:
        async with httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT_SECONDS) as client:
            response = await client.get(url, headers=headers, follow_redirects=True)
        response.raise_for_status()
        return response.text
    except (httpx.RequestError, httpx.HTTPStatusError) as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Cannot reach data-ingestion metrics",
        ) from exc

@router.get("/health", include_in_schema=False)
async def get_health(request: Request):
    """
    Proxy health check from data-ingestion-service
    """
    settings = get_settings()
    trace_id = get_or_create_trace_id(request)
    
    url = f"{settings.AI_BASE_URL}/health"
    headers = {TRACE_HEADER: trace_id}
    
    try:
        async with httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT_SECONDS) as client:
            response = await client.get(url, headers=headers, follow_redirects=True)
        response.raise_for_status()
        return response.json()
    except (httpx.RequestError, httpx.HTTPStatusError) as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Cannot reach data-ingestion health",
        ) from exc
