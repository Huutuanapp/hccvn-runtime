# ============================================
# File: hccvn-runtime/services/gateway-service/app/api/proxy_routes.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): httpx, fastapi, app.core.config, app.core.utils.trace
# Imports (VI): httpx, fastapi, app.core.config, app.core.utils.trace
# Functions (EN): route_request
# Functions (VI): route_request
# Classes (EN): none
# Classes (VI): none
# Variables (EN): router
# Variables (VI): router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/gateway-service/app/api/proxy_routes.py
"""
Gateway Proxy Routes

Purpose (EN):
- Forward client requests to Agent Router.
- Propagate X-Trace-Id end-to-end.
- No business logic, no policy, no audit write.

Purpose (VI):
- Chuyển tiếp request từ client sang Agent Router.
- Lan truyền X-Trace-Id xuyên suốt.
- Không xử lý nghiệp vụ, không policy, không ghi audit.
"""

import httpx
from fastapi import APIRouter, Request, HTTPException, status

from app.core.config import get_settings
from app.core.utils.trace import get_or_create_trace_id, TRACE_HEADER

router = APIRouter(prefix="/api/route", tags=["Proxy"])

# EN: Placeholder routers for procedure/intake paths referenced by app.main
# VI: Router placeholder cho duong dan procedure/intake tham chieu trong app.main
procedures_router = APIRouter(prefix="/api/procedures", tags=["Procedures"])
intake_router = APIRouter(prefix="/api/intake", tags=["Intake"])


@router.post("/")
async def route_request(request: Request):
    """
    EN:
    Forward request body to Agent Router `/route` endpoint.

    VI:
    Chuyển tiếp request body sang endpoint `/route` của Agent Router.
    """
    settings = get_settings()

    # --------------------------------------------------
    # Trace propagation
    # --------------------------------------------------
    trace_id = get_or_create_trace_id(request)

    try:
        payload = await request.json()
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid JSON body",
        )

    # --------------------------------------------------
    # Forward to Agent Router
    # --------------------------------------------------
    url = f"{settings.AGENT_ROUTER_BASE_URL}/route"
    last_err = None
    for attempt in range(2):
        try:
            async with httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT_SECONDS) as client:
                response = await client.post(
                    url,
                    json=payload,
                    headers={TRACE_HEADER: trace_id},
                )
            response.raise_for_status()
            break
        except httpx.RequestError as exc:
            last_err = exc
        except httpx.HTTPStatusError as exc:
            last_err = exc
        if attempt == 0:
            continue
    else:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Failed to forward request to Agent Router",
        ) from last_err

    # --------------------------------------------------
    # Return response as-is + trace_id
    # --------------------------------------------------
    data = response.json()
    data["trace_id"] = trace_id

    return data
