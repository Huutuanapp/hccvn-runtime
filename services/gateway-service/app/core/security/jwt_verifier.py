# ============================================
# File: hccvn-runtime/services/gateway-service/app/core/security/jwt_verifier.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): jose, typing, app.core.security.jwks_client, app.core.config
# Imports (VI): jose, typing, app.core.security.jwks_client, app.core.config
# Functions (EN): verify_jwt
# Functions (VI): verify_jwt
# Classes (EN): AuthError
# Classes (VI): AuthError
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
JWT Verifier (Gateway – FINAL)

EN:
- Runtime JWT verification at Gateway.
- RS256 only, JWKS-based.
- Single trust boundary.

VI:
- Xác thực JWT tại Gateway.
- Chỉ chấp nhận RS256, dùng JWKS.
- Gateway là ranh giới tin cậy duy nhất.
"""

from jose import jwt, JWTError
from typing import Dict, Any

from app.core.security.jwks_client import jwks_cache
from app.core.config import get_settings


class AuthError(Exception):
    """Raised when JWT verification fails."""


def verify_jwt(token: str) -> Dict[str, Any]:
    """
    Verify RS256 JWT access token.

    Steps:
    1. Read unverified header to get `kid`
    2. Resolve public key from JWKS cache
    3. Verify signature, issuer, exp
    """

    try:
        # 1️⃣ Read header (no verify)
        header = jwt.get_unverified_header(token)
        kid = header.get("kid")
        alg = header.get("alg")

        if alg != "RS256":
            raise AuthError("Invalid JWT algorithm")

        if not kid:
            raise AuthError("Missing kid in JWT header")

        # 2️⃣ Resolve public key via JWKS cache
        jwks = jwks_cache.get()
        key = jwks.get(kid)

        if not key:
            raise AuthError("Unknown kid")

        # 3️⃣ Verify token
        settings = get_settings()
        payload = jwt.decode(
            token,
            key,
            algorithms=["RS256"],
            issuer=settings.AUTH_ISSUER,
            audience=settings.AUTH_AUDIENCE,
            options={
                "verify_aud": True,
                "require": ["sub", "exp", "iat", "iss", "aud", "role"],
            },
        )

        return payload

    except JWTError as exc:
        raise AuthError("Invalid or expired token") from exc

