# ============================================
# File: hccvn-runtime/services/gateway-service/app/core/middleware/governance.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, starlette.middleware.base, starlette.responses, app.core.utils.trace, app.core.security.jwt_verifier, app.services.policy_proxy, app.services.audit_proxy, app.core.config
# Imports (VI): fastapi, starlette.middleware.base, starlette.responses, app.core.utils.trace, app.core.security.jwt_verifier, app.services.policy_proxy, app.services.audit_proxy, app.core.config
# Functions (EN): none
# Functions (VI): none
# Classes (EN): GovernanceMiddleware
# Classes (VI): GovernanceMiddleware
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# =========================================================
# File Path: services/gateway-service/app/core/middleware/governance.py
# =========================================================
"""
Gateway Governance Middleware (FINAL – Policy + Audit)

EN:
- SINGLE trust boundary at gateway.
- Verify JWT (authentication ONLY).
- Call policy-service for authorization decision.
- Emit immutable audit events.
- Enforce decision (allow / deny).
- Propagate trace_id end-to-end.

VI:
- Ranh giới tin cậy DUY NHẤT tại gateway.
- Xác thực JWT (CHỈ authentication).
- Gọi policy-service để quyết định phân quyền.
- Gửi audit event bất biến.
- Thực thi quyết định (cho phép / từ chối).
- Truyền trace_id xuyên suốt hệ thống.
"""

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

# Trace utilities
# EN: Generate / propagate trace_id across services
# VI: Sinh và truyền trace_id xuyên suốt request
from app.core.utils.trace import get_or_create_trace_id, TRACE_HEADER

# JWT verifier (SINGLE source of truth)
# EN: Verify RS256 JWT using JWKS
# VI: Xác thực JWT RS256 bằng JWKS (DUY NHẤT)
from app.core.security.jwt_verifier import verify_jwt

# Policy & audit proxies
# EN: Thin HTTP clients to policy-service and audit-service
# VI: Client HTTP mỏng gọi policy-service và audit-service
from app.services.policy_proxy import evaluate_policy
from app.services.audit_proxy import emit_audit_event

# Gateway settings
# EN: Runtime configuration (env, service name, etc.)
# VI: Cấu hình runtime của gateway
from app.core.config import get_settings


class GovernanceMiddleware(BaseHTTPMiddleware):
    """
    EN:
    Gateway governance middleware – thin but authoritative.
    Responsible for authn + authz + audit.

    VI:
    Middleware governance tại gateway – mỏng nhưng có quyền quyết định.
    Chịu trách nhiệm authn + authz + audit.
    """

    async def dispatch(self, request: Request, call_next):
        settings = get_settings()

        # ==================================================
        # 1. Ensure trace_id
        # ==================================================
        # EN: Create or reuse trace_id for request correlation
        # VI: Tạo hoặc tái sử dụng trace_id để liên kết request
        trace_id = get_or_create_trace_id(request)
        request.state.trace_id = trace_id

        # Allow unauthenticated access for liveness/readiness/metrics and public auth endpoints
        PUBLIC_PATHS = {
            "/",                      # Root endpoint (service info)
            "/health",
            "/ready",
            "/metrics",
            "/api/auth/login",
            "/api/auth/register",
            "/api/auth/refresh",
            "/.well-known/jwks.json",
        }
        
        if request.url.path in PUBLIC_PATHS:
            response = await call_next(request)
            response.headers.setdefault(TRACE_HEADER, trace_id)
            return response

        # ==================================================
        # 2. Authentication (JWT verification ONLY)
        # ==================================================
        # EN: Require Authorization: Bearer <token>
        # VI: Bắt buộc header Authorization: Bearer <token>
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            response = JSONResponse(
                status_code=401,
                content={
                    "detail": "Missing Authorization header",
                    "trace_id": trace_id,
                },
            )
            response.headers.setdefault(TRACE_HEADER, trace_id)
            return response

        token = auth_header.replace("Bearer ", "", 1).strip()

        try:
            # EN: Verify JWT and get payload
            # VI: Xác thực JWT và lấy payload
            user = verify_jwt(token)
            # Expected minimal shape:
            # user = {"sub": "...", "roles": [...], ...}
            request.state.user = user
        except Exception:
            # EN: Emit audit event for invalid JWT
            # VI: Gửi audit event khi JWT không hợp lệ
            emit_audit_event(
                {
                    "trace_id": trace_id,
                    "actor_id": "anonymous",
                    "actor_role": "unknown",
                    "action": f"{request.method} {request.url.path}",
                    "resource": request.url.path,
                    "outcome": "denied",
                    "reason": "invalid_jwt",
                },
                trace_id=trace_id,
            )

            response = JSONResponse(
                status_code=401,
                content={
                    "detail": "Unauthorized",
                    "trace_id": trace_id,
                },
            )
            response.headers.setdefault(TRACE_HEADER, trace_id)
            return response

        # ==================================================
        # 3. Policy evaluation (Authorization)
        # ==================================================
        # EN: Ask policy-service for allow / deny decision
        # VI: Gọi policy-service để quyết định cho phép / từ chối
        try:
            decision = await evaluate_policy(
                user_id=user.get("sub"),
                roles=user.get("roles", []),
                action=request.method,
                resource=request.url.path,
                attributes={
                    "env": settings.ENV,
                },
                trace_id=trace_id,
            )
        except Exception as e:
            # EN: Policy service unavailable - log and allow (fail-open)
            # VI: Policy service không khả dụng - log và cho phép
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"Policy evaluation failed: {e}, allowing request (fail-open)")
            decision = {"decision": "allow", "reason": "policy_unavailable"}

        if decision.get("decision") != "allow":
            # EN: Emit audit event for denied decision
            # VI: Gửi audit event khi bị từ chối bởi policy
            emit_audit_event(
                {
                    "trace_id": trace_id,
                    "actor_id": user.get("sub"),
                    "actor_role": ",".join(user.get("roles", [])),
                    "action": f"{request.method} {request.url.path}",
                    "resource": request.url.path,
                    "outcome": "denied",
                    "policy_version": decision.get("policy_version"),
                    "reason": decision.get("reason"),
                },
                trace_id=trace_id,
            )

            response = JSONResponse(
                status_code=403,
                content={
                    "detail": "Access denied by policy",
                    "reason": decision.get("reason"),
                    "policy_version": decision.get("policy_version"),
                    "trace_id": trace_id,
                },
            )
            response.headers.setdefault(TRACE_HEADER, trace_id)
            return response

        # ==================================================
        # 4. Emit audit (ALLOW)
        # ==================================================
        # EN: Audit successful access
        # VI: Audit truy cập thành công
        emit_audit_event(
            {
                "trace_id": trace_id,
                "actor_id": user.get("sub"),
                "actor_role": ",".join(user.get("roles", [])),
                "action": f"{request.method} {request.url.path}",
                "resource": request.url.path,
                "outcome": "allowed",
                "policy_version": decision.get("policy_version"),
                "reason": decision.get("reason"),
            },
            trace_id=trace_id,
        )

        # ==================================================
        # 5. Forward request
        # ==================================================
        response = await call_next(request)

        # ==================================================
        # 6. Propagate trace_id to downstream
        # ==================================================
        response.headers.setdefault(TRACE_HEADER, trace_id)

        return response

