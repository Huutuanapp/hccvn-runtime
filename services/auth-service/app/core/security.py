# ============================================
# File: hccvn-runtime/services/auth-service/app/core/security.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): datetime, pathlib, typing, jose, app.core.config
# Imports (VI): datetime, pathlib, typing, jose, app.core.config
# Functions (EN): _load_active_key, _load_public_key, sign_access_token, sign_refresh_token, verify_refresh_token
# Functions (VI): _load_active_key, _load_public_key, sign_access_token, sign_refresh_token, verify_refresh_token
# Classes (EN): none
# Classes (VI): none
# Variables (EN): settings, KEYS_DIR, ACTIVE_DIR
# Variables (VI): settings, KEYS_DIR, ACTIVE_DIR
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
Core Security – JWT Signer (FINAL, SECURITY-FROZEN)

EN:
- ONLY responsibility: sign JWT using ACTIVE RSA key (RS256).
- Embed `kid` for JWKS key rotation.
- NO runtime verification.

VI:
- CHỈ ký JWT bằng RSA key đang active.
- Gắn `kid` để Gateway verify qua JWKS.
- KHÔNG verify runtime.
"""

from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional, Dict
from jose import jwt, JWTError
from app.core.config import get_settings

settings = get_settings()

KEYS_DIR = Path("app/keys")
ACTIVE_DIR = KEYS_DIR / "active"


def _load_active_key() -> tuple[str, str]:
    try:
        kid_path = ACTIVE_DIR / "key_id.txt"
        private_path = ACTIVE_DIR / "private.pem"
        
        if not kid_path.exists():
            raise FileNotFoundError(f"Key ID file not found: {kid_path}")
        if not private_path.exists():
            raise FileNotFoundError(f"Private key file not found: {private_path}")
        
        kid = kid_path.read_text().strip()
        if not kid:
            raise ValueError("Key ID file is empty")
        
        private_key = private_path.read_text()
        if not private_key:
            raise ValueError("Private key file is empty")
        
        return kid, private_key
    except Exception as e:
        logger.error(f"Failed to load active key: {e}")
        raise RuntimeError(f"Cannot load JWT signing keys: {e}") from e


def _load_public_key() -> str:
    """Load public key for token verification."""
    try:
        public_path = ACTIVE_DIR / "public.pem"
        if not public_path.exists():
            raise FileNotFoundError(f"Public key file not found: {public_path}")
        
        public_key = public_path.read_text()
        if not public_key:
            raise ValueError("Public key file is empty")
        
        return public_key
    except Exception as e:
        logger.error(f"Failed to load public key: {e}")
        raise RuntimeError(f"Cannot load JWT verification key: {e}") from e


def sign_access_token(*, user_id: str, role: str, token_type: str = "access") -> str:
    """
    Sign ACCESS TOKEN using RS256.
    
    EN: Short-lived token for API authorization (15 minutes).
    VI: Token ngắn hạn cho phân quyền API (15 phút).
    """
    kid, private_key = _load_active_key()
    now = datetime.now(timezone.utc)

    role_value = role
    if isinstance(role, str):
        role_upper = role.upper()
        role_lower = role.lower()

        if role_lower in {"admin", "user", "service", "system"}:
            role_value = role_lower
        elif role_upper == "ADMIN":
            role_value = "admin"
        elif role_upper in {"RECEIVER", "REVIEWER", "APPROVER"}:
            role_value = "user"
        elif role_upper in {"SERVICE", "SYSTEM"}:
            role_value = role_upper.lower()
        else:
            raise ValueError("Unsupported role for JWT contract")

    payload = {
        "sub": user_id,
        "role": role_value,
        "type": token_type,
        "iss": settings.JWT_ISSUER,
        "aud": settings.JWT_AUDIENCE,
        "iat": int(now.timestamp()),
        "exp": int(
            (now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)).timestamp()
        ),
    }

    return jwt.encode(
        payload,
        private_key,
        algorithm="RS256",
        headers={"kid": kid, "typ": "JWT"},
    )


def sign_refresh_token(*, user_id: str) -> str:
    """
    Sign REFRESH TOKEN using RS256.
    
    EN: Long-lived token for obtaining new access tokens (7 days).
    VI: Token dài hạn để lấy access token mới (7 ngày).
    
    Security:
    - Minimal payload (only user_id and type)
    - Same RS256 algorithm for consistency
    - Can be verified by auth-service using public key
    - Should be stored in httpOnly cookie
    """
    kid, private_key = _load_active_key()
    now = datetime.now(timezone.utc)

    payload = {
        "sub": user_id,
        "type": "refresh",
        "iss": settings.JWT_ISSUER,
        "aud": settings.JWT_AUDIENCE,
        "iat": int(now.timestamp()),
        "exp": int(
            (now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)).timestamp()
        ),
    }

    return jwt.encode(
        payload,
        private_key,
        algorithm="RS256",
        headers={"kid": kid, "typ": "JWT"},
    )


def verify_refresh_token(token: str) -> Optional[Dict]:
    """
    Verify REFRESH TOKEN (RS256).
    
    EN: Validates token signature and expiry using public key.
    VI: Xác thực chữ ký và hết hạn token bằng public key.
    
    Args:
        token: JWT refresh token string
        
    Returns:
        Token payload dict if valid, None if invalid
        
    Validation:
    - Signature verification using RSA public key
    - Expiry check
    - Type verification (must be "refresh")
    - Issuer verification
    """
    try:
        public_key = _load_public_key()
        
        payload = jwt.decode(
            token,
            public_key,
            algorithms=["RS256"],
            issuer=settings.JWT_ISSUER,
            audience=settings.JWT_AUDIENCE,
            options={
                "verify_aud": True,
                "require": ["sub", "exp", "iat", "iss", "aud"],
            },
        )
        
        # Verify token type
        if payload.get("type") != "refresh":
            return None
            
        return payload
        
    except JWTError:
        return None
    except Exception:
        return None