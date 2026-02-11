# ============================================
# File: hccvn-runtime/services/gateway-service/app/core/http_security.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, starlette.responses
# Imports (VI): typing, starlette.responses
# Functions (EN): apply_security_headers, _secure_cookie_value, configure_secure_cookies, apply_gateway_security
# Functions (VI): apply_security_headers, _secure_cookie_value, configure_secure_cookies, apply_gateway_security
# Classes (EN): none
# Classes (VI): none
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/gateway-service/app/core/http_security.py
"""
HTTP Security Utilities (Gateway Layer)

Purpose (EN):
- Apply standard HTTP security headers at Gateway level.
- Enforce secure cookie attributes in a HTTP-compliant way.
- Does NOT handle authentication or authorization.

Purpose (VI):
- Áp dụng HTTP security headers chuẩn tại Gateway.
- Ép các thuộc tính cookie an toàn theo đúng chuẩn HTTP.
- KHÔNG xử lý xác thực hay phân quyền.
"""

from typing import List
from starlette.responses import Response


# ==========================================================
# HTTP SECURITY HEADERS
# ==========================================================

def apply_security_headers(response: Response) -> Response:
    """
    Apply HTTP security headers to the response.

    Headers:
    - Strict-Transport-Security
    - X-Frame-Options
    - X-Content-Type-Options
    - Referrer-Policy
    - Permissions-Policy
    - Content-Security-Policy
    """

    response.headers.setdefault(
        "Strict-Transport-Security",
        "max-age=63072000; includeSubDomains; preload",
    )

    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault(
        "Referrer-Policy",
        "strict-origin-when-cross-origin",
    )

    response.headers.setdefault(
        "Permissions-Policy",
        "geolocation=(), microphone=(), camera=()",
    )

    # Minimal, safe default CSP for API Gateway
    response.headers.setdefault(
        "Content-Security-Policy",
        "default-src 'none'; frame-ancestors 'none';",
    )

    return response


# ==========================================================
# SECURE COOKIE HANDLING (HTTP-COMPLIANT)
# ==========================================================

def _secure_cookie_value(cookie: str) -> str:
    """
    Ensure a Set-Cookie value contains secure attributes.
    """
    value = cookie

    if "HttpOnly" not in value:
        value += "; HttpOnly"

    if "Secure" not in value:
        value += "; Secure"

    if "SameSite" not in value:
        value += "; SameSite=Lax"

    return value


def configure_secure_cookies(response: Response) -> Response:
    """
    Enforce secure attributes on all Set-Cookie headers.

    IMPORTANT:
    - Correctly handles MULTIPLE Set-Cookie headers.
    - Does NOT break existing cookie values.
    """

    # Starlette stores multiple Set-Cookie headers internally
    raw_headers: List[tuple] = list(response.raw_headers)
    new_headers: List[tuple] = []

    for key, value in raw_headers:
        if key.lower() == b"set-cookie":
            secured = _secure_cookie_value(value.decode("utf-8"))
            new_headers.append((key, secured.encode("utf-8")))
        else:
            new_headers.append((key, value))

    response.raw_headers = new_headers
    return response


# ==========================================================
# CONVENIENCE HELPER (RECOMMENDED)
# ==========================================================

def apply_gateway_security(response: Response) -> Response:
    """
    Apply all gateway-level security protections.

    Usage:
        response = apply_gateway_security(response)
    """
    response = apply_security_headers(response)
    response = configure_secure_cookies(response)
    return response