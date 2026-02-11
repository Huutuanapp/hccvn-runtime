# ============================================
# File: hccvn-runtime/services/gateway-service/app/api/auth_routes.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): httpx, fastapi, typing, app.core.config, app.core.utils.trace
# Imports (VI): httpx, fastapi, typing, app.core.config, app.core.utils.trace
# Functions (EN): proxy_to_auth_service, login, register, refresh_token, get_current_user, get_jwks, health
# Functions (VI): proxy_to_auth_service, login, register, refresh_token, get_current_user, get_jwks, health
# Classes (EN): none
# Classes (VI): none
# Variables (EN): router
# Variables (VI): router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md

Gateway Auth Proxy Routes

EN:
- Forward authentication requests to auth-service
- Public endpoints: login, register, refresh, jwks
- No auth required for these endpoints (handled by middleware whitelist)

VI:
- Chuyển tiếp request xác thực sang auth-service
- Endpoint công khai: đăng nhập, đăng ký, làm mới token, jwks
- Không cần xác thực (đã whitelist trong middleware)
"""

import httpx
from fastapi import APIRouter, Request, HTTPException, status, Response
from typing import Dict, Any

from app.core.config import get_settings
from app.core.utils.trace import get_or_create_trace_id, TRACE_HEADER

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


async def proxy_to_auth_service(
    request: Request,
    path: str,
    method: str = "POST",
) -> Dict[str, Any]:
    """
    Forward request to auth-service
    
    Args:
        request: FastAPI request object
        path: Auth service endpoint path (e.g., "/login", "/register")
        method: HTTP method
        
    Returns:
        JSON response from auth service
        
    Raises:
        HTTPException: If auth service is unavailable or returns error
    """
    settings = get_settings()
    trace_id = get_or_create_trace_id(request)
    
    # Build target URL
    url = f"{settings.AUTH_BASE_URL}{path}"
    
    # Get request body
    try:
        body = await request.json() if method in ["POST", "PUT", "PATCH"] else None
    except Exception:
        body = None
    
    # Prepare headers
    headers = {TRACE_HEADER: trace_id}
    
    # Copy relevant headers from original request
    if "Content-Type" in request.headers:
        headers["Content-Type"] = request.headers["Content-Type"]
    if "Authorization" in request.headers:
        headers["Authorization"] = request.headers["Authorization"]
    
    # Forward request with retry
    last_error = None
    for attempt in range(2):
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.request(
                    method=method,
                    url=url,
                    json=body,
                    headers=headers,
                )
            
            # Return response (including error responses like 401, 400)
            response.raise_for_status()
            return response.json()
            
        except httpx.HTTPStatusError as exc:
            # Pass through HTTP errors from auth service (400, 401, etc.)
            raise HTTPException(
                status_code=exc.response.status_code,
                detail=exc.response.json() if exc.response.text else {
                    "detail": f"Auth service error: {exc.response.status_code}"
                }
            )
        except (httpx.RequestError, httpx.ConnectError) as exc:
            last_error = exc
            if attempt == 0:
                continue  # Retry once
    
    # All retries failed
    raise HTTPException(
        status_code=status.HTTP_502_BAD_GATEWAY,
        detail={
            "error": "Auth service unavailable",
            "trace_id": trace_id
        }
    ) from last_error


@router.post("/login")
async def login(request: Request):
    """
    User login
    
    POST /api/auth/login
    Body: {"email": "user@example.com", "password": "password"}
    Response: {"access_token": "...", "token_type": "bearer", "expires_in": 3600}
    """
    return await proxy_to_auth_service(request, "/api/auth/login", method="POST")


@router.post("/register")
async def register(request: Request):
    """
    User registration
    
    POST /api/auth/register
    Body: {"email": "...", "password": "...", "full_name": "..."}
    Response: {"user": {...}, "access_token": "..."}
    """
    return await proxy_to_auth_service(request, "/api/auth/register", method="POST")


@router.post("/refresh")
async def refresh_token(request: Request):
    """
    Refresh access token
    
    POST /api/auth/refresh
    Body: {"refresh_token": "..."}
    Response: {"access_token": "...", "token_type": "bearer"}
    """
    return await proxy_to_auth_service(request, "/api/auth/refresh", method="POST")


@router.get("/me")
async def get_current_user(request: Request):
    """
    Get current user profile (requires auth)
    
    GET /api/auth/me
    Headers: Authorization: Bearer <token>
    Response: {"id": "...", "email": "...", "full_name": "...", "roles": [...]}
    """
    return await proxy_to_auth_service(request, "/api/auth/me", method="GET")


@router.get("/.well-known/jwks.json")
async def get_jwks(request: Request):
    """
    Get JSON Web Key Set for JWT verification
    
    GET /api/auth/.well-known/jwks.json
    Response: {"keys": [{...}]}
    """
    settings = get_settings()
    trace_id = get_or_create_trace_id(request)
    
    url = f"{settings.AUTH_BASE_URL}/.well-known/jwks.json"
    
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(url, headers={TRACE_HEADER: trace_id})
        response.raise_for_status()
        return response.json()
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail={
                "error": "Failed to fetch JWKS",
                "trace_id": trace_id
            }
        ) from exc


@router.get("/health")
async def health():
    """Auth proxy health check (no forwarding)"""
    return {"status": "ok", "proxy": "auth"}
