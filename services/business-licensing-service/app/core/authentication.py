# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/core/authentication.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, enum, os, datetime, functools, jwt
# Imports (VI): typing, enum, os, datetime, functools, jwt
# Functions (EN): _get_jwks_client, get_authentication_strategy, authenticate_with_fallback, log_authentication_method_used
# Functions (VI): _get_jwks_client, get_authentication_strategy, authenticate_with_fallback, log_authentication_method_used
# Classes (EN): JWTClaims, JWTAuthenticationManager, AuthenticationStrategy
# Classes (VI): JWTClaims, JWTAuthenticationManager, AuthenticationStrategy
# Variables (EN): JWT_SECRET, JWT_ALGORITHM, JWT_EXPIRY_HOURS, JWT_ISSUER, JWT_AUDIENCE, JWT_PUBLIC_KEY, JWT_JWKS_URL, ALLOW_LEGACY_HS256
# Variables (VI): JWT_SECRET, JWT_ALGORITHM, JWT_EXPIRY_HOURS, JWT_ISSUER, JWT_AUDIENCE, JWT_PUBLIC_KEY, JWT_JWKS_URL, ALLOW_LEGACY_HS256
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File: services/business-licensing-service/app/core/authentication.py
# PHASE 12 – AUDIT LOGGING & TRANSACTION SAFETY
# JWT AUTHENTICATION WITH BACKWARD COMPATIBILITY

"""
JWT Authentication Manager
Trình quản lý Xác thực JWT

Handles JWT token parsing and role extraction from claims.
Xử lý phân tích token JWT và trích xuất vai trò từ yêu cầu.

Provides backward compatibility for header-based role assumption.
Cung cấp khả năng tương thích ngược cho giả định vai trò dựa trên header.

Supports both:
1. JWT claims-based authentication (production preferred)
2. Header-based role assumption (legacy, development only)

Hỗ trợ cả hai:
1. Xác thực dựa trên JWT claims (ưu tiên sản xuất)
2. Giả định vai trò dựa trên header (kế thừa, chỉ phát triển)
"""

from typing import Optional, Dict, Any
from enum import Enum
import os
from datetime import datetime, timedelta, timezone
from functools import lru_cache

import jwt
from jwt import PyJWTError
from jwt import PyJWKClient


# ============================================================================
# JWT CONFIGURATION
# CẤU HÌNH JWT
# ============================================================================

# JWT_SECRET should come from environment (keep secure!)
# JWT_SECRET nên đến từ biến môi trường (giữ an toàn!)
JWT_SECRET = os.getenv("JWT_SECRET", "dev-secret-key-change-in-production")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "RS256")
JWT_EXPIRY_HOURS = 24

JWT_ISSUER = os.getenv("AUTH_ISSUER", os.getenv("JWT_ISSUER", "hccvn-ai-auth"))
JWT_AUDIENCE = os.getenv("AUTH_AUDIENCE", os.getenv("JWT_AUDIENCE", "hccvn-ai-clients"))
JWT_PUBLIC_KEY = os.getenv("JWT_PUBLIC_KEY", "")
JWT_JWKS_URL = os.getenv("AUTH_JWKS_URL", os.getenv("JWT_JWKS_URL", ""))
ALLOW_LEGACY_HS256 = os.getenv("ALLOW_LEGACY_HS256", "false").lower() == "true"


# ============================================================================
# JWT CLAIMS STRUCTURE
# CẤU TRÚC CÁC YÊUDỊCH JWT
# ============================================================================

class JWTClaims:
    """
    Represents decoded JWT claims.
    Đại diện cho các yêu cầu JWT đã giải mã.

    Standard claims:
    - sub (subject): User ID / ID người dùng
    - role: User role / Vai trò người dùng
    - iat (issued at): Timestamp / Dấu thời gian
    - exp (expires): Timestamp / Dấu thời gian

    Custom claims:
    - procedure_scope: Optional procedure type restrictions
    """

    def __init__(
        self,
        subject: str,  # User ID
        role: str,     # User role
        issued_at: datetime,
        expires_at: datetime,
        procedure_scope: Optional[str] = None
    ):
        """
        Initialize JWT claims.
        Khởi tạo các yêu cầu JWT.

        Args:
            subject: Subject claim (user ID) / Yêu cầu subject (ID người dùng)
            role: Role claim / Yêu cầu vai trò
            issued_at: Issued at timestamp / Dấu thời gian phát hành
            expires_at: Expiration timestamp / Dấu thời gian hết hạn
            procedure_scope: Optional scope restriction / Giới hạn phạm vi tùy chọn
        """
        self.subject = subject
        self.role = role
        self.issued_at = issued_at
        self.expires_at = expires_at
        self.procedure_scope = procedure_scope

    def is_expired(self) -> bool:
        """
        Check if token is expired.
        Kiểm tra xem token đã hết hạn chưa.

        Returns:
            True if expired / True nếu hết hạn
        """
        return datetime.now(timezone.utc) > self.expires_at

    @staticmethod
    def from_dict(claims: Dict[str, Any]) -> 'JWTClaims':
        """
        Create JWTClaims from dictionary.
        Tạo JWTClaims từ từ điển.

        Args:
            claims: Claims dictionary / Từ điển yêu cầu

        Returns:
            JWTClaims instance / Instance JWTClaims
        """
        return JWTClaims(
            subject=claims.get("sub", "unknown"),
            role=claims.get("role", "USER"),
            issued_at=datetime.fromtimestamp(claims.get("iat", 0)),
            expires_at=datetime.fromtimestamp(claims.get("exp", 0)),
            procedure_scope=claims.get("procedure_scope")
        )


# ============================================================================
# JWT AUTHENTICATION MANAGER
# TRÌNH QUẢN LÝ XÁC THỰC JWT
# ============================================================================

class JWTAuthenticationManager:
    """
    Handles JWT token parsing and validation.
    Xử lý phân tích và xác thực token JWT.

    Responsibilities:
    - Decode JWT tokens
    - Validate signatures
    - Extract claims (especially role)
    - Provide fallback for legacy header-based auth

    Trách nhiệm:
    - Giải mã token JWT
    - Xác thực chữ ký
    - Trích xuất yêu cầu (đặc biệt là vai trò)
    - Cung cấp fallback cho xác thực dựa trên header kế thừa
    """

    @staticmethod
    def extract_role_from_token(token: str) -> Optional[str]:
        """
        Extract role from JWT token.
        Trích xuất vai trò từ token JWT.

        In production with proper JWT library:
        ---
        try:
            claims = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
            return claims.get("role")
        except PyJWTError:
            return None
        ---

        Current implementation (development):
        - Returns None (forces fallback to header-based role)
        - In production, uncomment JWT library and implement properly

        Args:
            token: JWT token string / Chuỗi token JWT

        Returns:
            Role string if valid token / Chuỗi vai trò nếu token hợp lệ
            None if token invalid / None nếu token không hợp lệ
        """
        claims = JWTAuthenticationManager._decode_token(token)
        if not claims:
            return None
        return claims.get("role")

    @staticmethod
    def extract_claims_from_token(token: str) -> Optional[JWTClaims]:
        """
        Extract all claims from JWT token.
        Trích xuất tất cả yêu cầu từ token JWT.

        Args:
            token: JWT token string / Chuỗi token JWT

        Returns:
            JWTClaims if valid token / JWTClaims nếu token hợp lệ
            None if token invalid / None nếu token không hợp lệ
        """
        claims = JWTAuthenticationManager._decode_token(token)
        if not claims:
            return None
        return JWTClaims.from_dict(claims)

    @staticmethod
    def create_token(
        subject: str,
        role: str,
        procedure_scope: Optional[str] = None,
        hours_valid: int = JWT_EXPIRY_HOURS
    ) -> str:
        """
        Create signed JWT token.
        Tạo token JWT ký.

        Args:
            subject: User ID / ID người dùng
            role: User role / Vai trò người dùng
            procedure_scope: Optional scope restriction / Giới hạn phạm vi tùy chọn
            hours_valid: Token validity duration / Thời lượng hợp lệ token

        Returns:
            JWT token string / Chuỗi token JWT

        NOTE: In production, implement full JWT signing
        LƯU Ý: Trong sản xuất, triển khai ký JWT đầy đủ
        """
        # NOTE: Business-licensing-service should not issue tokens.
        raise NotImplementedError("Token issuing is not supported in this service")

    @staticmethod
    def _decode_token(token: str) -> Optional[Dict[str, Any]]:
        """
        Decode and validate JWT token (RS256 preferred; optional HS256 legacy).
        """
        if not token:
            return None

        # RS256 via JWKS or public key
        try:
            if JWT_PUBLIC_KEY:
                payload = jwt.decode(
                    token,
                    JWT_PUBLIC_KEY,
                    algorithms=["RS256"],
                    issuer=JWT_ISSUER,
                    audience=JWT_AUDIENCE,
                    options={"require": ["sub", "exp", "iat", "iss", "aud"]},
                )
                if payload.get("type") not in (None, "access"):
                    return None
                return payload

            if JWT_JWKS_URL:
                jwks_client = _get_jwks_client(JWT_JWKS_URL)
                signing_key = jwks_client.get_signing_key_from_jwt(token).key
                payload = jwt.decode(
                    token,
                    signing_key,
                    algorithms=["RS256"],
                    issuer=JWT_ISSUER,
                    audience=JWT_AUDIENCE,
                    options={"require": ["sub", "exp", "iat", "iss", "aud"]},
                )
                if payload.get("type") not in (None, "access"):
                    return None
                return payload
        except PyJWTError:
            pass
        except Exception:
            pass

        # Optional legacy HS256 (disabled by default)
        if ALLOW_LEGACY_HS256 and JWT_SECRET:
            try:
                payload = jwt.decode(
                    token,
                    JWT_SECRET,
                    algorithms=["HS256"],
                    issuer=JWT_ISSUER,
                    audience=JWT_AUDIENCE,
                    options={"require": ["sub", "exp", "iat", "iss", "aud"]},
                )
                if payload.get("type") not in (None, "access"):
                    return None
                return payload
            except PyJWTError:
                return None
            except Exception:
                return None

        return None


@lru_cache(maxsize=1)
def _get_jwks_client(jwks_url: str) -> PyJWKClient:
    return PyJWKClient(jwks_url)


# ============================================================================
# BACKWARD COMPATIBILITY HELPER
# TRỢ GIÚP TƯƠNG THÍCH NGƯỢC
# ============================================================================

class AuthenticationStrategy(str, Enum):
    """
    Supported authentication strategies.
    Các chiến lược xác thực được hỗ trợ.
    """
    JWT_CLAIMS = "jwt_claims"          # JWT token with role in claims
    HEADER_BASED = "header_based"       # Legacy: X-Role header
    AUTO_DETECT = "auto_detect"         # Try JWT first, fall back to header


def get_authentication_strategy() -> AuthenticationStrategy:
    """
    Get configured authentication strategy.
    Nhận chiến lược xác thực được cấu hình.

    Default: AUTO_DETECT (try JWT claims first, then header)
    Mặc định: AUTO_DETECT (cố gắng JWT claims trước, sau đó header)

    Returns:
        Authentication strategy / Chiến lược xác thực
    """
    strategy = os.getenv("AUTH_STRATEGY", "auto_detect").lower()

    try:
        return AuthenticationStrategy(strategy)
    except ValueError:
        # Invalid strategy, use auto-detect
        return AuthenticationStrategy.AUTO_DETECT


def authenticate_with_fallback(
    token: Optional[str],
    header_role: Optional[str],
    strategy: AuthenticationStrategy = AuthenticationStrategy.AUTO_DETECT
) -> Optional[str]:
    """
    Authenticate using configured strategy with fallback.
    Xác thực bằng chiến lược được cấu hình với fallback.

    Priority:
    1. If AUTO_DETECT or JWT_CLAIMS: Try JWT token parsing
    2. If JWT parsing fails or HEADER_BASED: Use header role
    3. If both fail: Return None (unauthenticated)

    Ưu tiên:
    1. Nếu AUTO_DETECT hoặc JWT_CLAIMS: Cố gắng phân tích token JWT
    2. Nếu phân tích JWT thất bại hoặc HEADER_BASED: Sử dụng vai trò header
    3. Nếu cả hai thất bại: Trả về None (không xác thực)

    Args:
        token: JWT token from Authorization header / Token JWT từ header Ủy quyền
        header_role: Role from X-Role header (legacy) / Vai trò từ header X-Role
        strategy: Authentication strategy to use / Chiến lược xác thực để sử dụng

    Returns:
        Authenticated role string / Chuỗi vai trò được xác thực
        None if authentication failed / None nếu xác thực thất bại
    """
    if strategy in [AuthenticationStrategy.JWT_CLAIMS, AuthenticationStrategy.AUTO_DETECT]:
        if token:
            role = JWTAuthenticationManager.extract_role_from_token(token)
            if role:
                return role

    # Fallback to header-based role
    # Quay lại vai trò dựa trên header
    if header_role:
        return header_role

    return None


# ============================================================================
# MIGRATION HELPER
# TRỢ GIÚP CHUYỂN ĐỔI
# ============================================================================

def log_authentication_method_used(method: str) -> None:
    """
    Log which authentication method was used.
    Ghi âm phương pháp xác thực nào được sử dụng.

    For monitoring transition from header-based to JWT-based auth.
    Để giám sát chuyển đổi từ xác thực dựa trên header sang JWT.

    Args:
        method: Authentication method used / Phương pháp xác thực được sử dụng
    """
    import logging
    logger = logging.getLogger("auth")
    logger.debug(f"Authentication method: {method}")