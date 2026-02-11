# ============================================
# File: hccvn-runtime/services/auth-service/app/services/jwt_service.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): datetime, typing, jwt, app.core.config, app.models.user
# Imports (VI): datetime, typing, jwt, app.core.config, app.models.user
# Functions (EN): create_access_token, create_refresh_token, verify_token, decode_token_without_verification, extract_user_id_from_token, extract_role_from_token
# Functions (VI): create_access_token, create_refresh_token, verify_token, decode_token_without_verification, extract_user_id_from_token, extract_role_from_token
# Classes (EN): none
# Classes (VI): none
# Variables (EN): settings
# Variables (VI): settings
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
⚠️ LEGACY JWT SERVICE – DISABLED

EN:
- Legacy JWT verify/sign logic.
- Disabled to enforce RS256 + Gateway-first architecture.

VI:
- Logic JWT cũ (HS256 / legacy).
- ĐÃ BỊ VÔ HIỆU HOÁ.
"""

"""
File: services/auth-service/app/services/jwt_service.py
Purpose: JWT token generation and validation
EN: Secure JSON Web Token operations for authentication
VI: Thao tác JSON Web Token an toàn cho xác thực

SECURITY REQUIREMENTS:
- JWT signed with HS256 algorithm
- Short-lived access tokens (30 minutes)
- Longer refresh tokens (7 days)
- Token expiry enforced
"""

from datetime import datetime, timedelta
from typing import Optional, Dict
import jwt
from app.core.config import get_settings
from app.models.user import UserRole

settings = get_settings()


def create_access_token(user_id: int, email: str, role: UserRole) -> str:
    """
    Create JWT access token for authenticated user.
    
    EN: Generates short-lived token for API requests (30 minutes)
    VI: Tạo token ngắn hạn cho các yêu cầu API (30 phút)
    
    Args:
        user_id: User's database ID
        email: User's email address
        role: User's role (RECEIVER, REVIEWER, APPROVER, ADMIN)
        
    Returns:
        JWT token string
        
    Token Payload:
        {
            "sub": "user_id",           # Subject (user ID)
            "email": "user@example.com",
            "role": "RECEIVER",
            "exp": 1234567890,          # Expiration timestamp
            "iat": 1234567890,          # Issued at timestamp
            "type": "access"
        }
        
    Example:
        token = create_access_token(
            user_id=123,
            email="officer@hccvn.gov.vn",
            role=UserRole.REVIEWER
        )
        # Returns: "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
        
    Security:
    - Short expiry (30 minutes) limits damage if token stolen
    - Role included for permission checks
    - Signed with secret key (cannot be forged)
    """
    now = datetime.utcnow()
    expires = now + timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
    
    payload = {
        "sub": str(user_id),  # Subject: User ID
        "email": email,
        "role": role.value,   # Convert enum to string
        "exp": expires,       # Expiration time
        "iat": now,          # Issued at
        "type": "access"
    }
    
    token = jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )
    
    return token


def create_refresh_token(user_id: int) -> str:
    """
    Create JWT refresh token for long-term sessions.
    
    EN: Generates long-lived token for obtaining new access tokens (7 days)
    VI: Tạo token dài hạn để lấy access token mới (7 ngày)
    
    Args:
        user_id: User's database ID
        
    Returns:
        JWT refresh token string
        
    Token Payload:
        {
            "sub": "user_id",
            "exp": 1234567890,
            "iat": 1234567890,
            "type": "refresh"
        }
        
    Example:
        refresh_token = create_refresh_token(user_id=123)
        
    Usage:
    1. Client stores refresh token securely (httpOnly cookie)
    2. When access token expires, client sends refresh token
    3. Server validates refresh token and issues new access token
    4. Client continues making requests with new access token
    
    Security:
    - Minimal payload (only user ID)
    - Must be stored securely (httpOnly cookie, not localStorage)
    - Can be revoked by adding to blacklist
    """
    now = datetime.utcnow()
    expires = now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    
    payload = {
        "sub": str(user_id),
        "exp": expires,
        "iat": now,
        "type": "refresh"
    }
    
    token = jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )
    
    return token


def verify_token(token: str, expected_type: str = "access") -> Optional[Dict]:
    """
    Verify and decode JWT token.
    
    EN: Validates token signature and expiry, returns payload if valid
    VI: Xác thực chữ ký và hết hạn token, trả về payload nếu hợp lệ
    
    Args:
        token: JWT token string
        expected_type: Expected token type ("access" or "refresh")
        
    Returns:
        Token payload dict if valid, None if invalid
        
    Validation:
    - Signature verification (prevents tampering)
    - Expiry check (rejects expired tokens)
    - Type verification (access vs refresh)
    
    Example:
        payload = verify_token(token, expected_type="access")
        if payload:
            user_id = int(payload["sub"])
            role = payload["role"]
        else:
            # Token invalid or expired
            raise HTTPException(401, "Invalid token")
    
    Error Handling:
    - jwt.ExpiredSignatureError: Token expired
    - jwt.InvalidTokenError: Invalid signature or format
    - Type mismatch: Wrong token type (access vs refresh)
    """
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )
        
        # Verify token type
        if payload.get("type") != expected_type:
            return None
        
        return payload
        
    except jwt.ExpiredSignatureError:
        # Token has expired
        return None
    except jwt.InvalidTokenError:
        # Invalid signature or malformed token
        return None


def decode_token_without_verification(token: str) -> Optional[Dict]:
    """
    Decode JWT token without verifying signature (for debugging only).
    
    EN: Returns token payload without security checks (INSECURE - debug only)
    VI: Trả về payload token không có kiểm tra bảo mật (KHÔNG AN TOÀN - chỉ debug)
    
    Args:
        token: JWT token string
        
    Returns:
        Token payload dict or None if malformed
        
    WARNING:
    - DO NOT use for authentication decisions
    - Only for logging/debugging
    - Signature is NOT verified
    
    Example:
        payload = decode_token_without_verification(token)
    """
    try:
        payload = jwt.decode(
            token,
            options={"verify_signature": False}
        )
        return payload
    except jwt.InvalidTokenError:
        return None


def extract_user_id_from_token(token: str) -> Optional[int]:
    """
    Extract user ID from verified token.
    
    EN: Verifies token and returns user ID if valid
    VI: Xác thực token và trả về ID người dùng nếu hợp lệ
    
    Args:
        token: JWT access token
        
    Returns:
        User ID (integer) if valid, None if invalid
        
    Example:
        user_id = extract_user_id_from_token(token)
        if user_id:
            user = db.query(User).filter(User.id == user_id).first()
    """
    payload = verify_token(token, expected_type="access")
    if payload:
        try:
            return int(payload["sub"])
        except (ValueError, KeyError):
            return None
    return None


def extract_role_from_token(token: str) -> Optional[UserRole]:
    """
    Extract user role from verified token.
    
    EN: Verifies token and returns role if valid
    VI: Xác thực token và trả về vai trò nếu hợp lệ
    
    Args:
        token: JWT access token
        
    Returns:
        UserRole enum if valid, None if invalid
        
    Example:
        role = extract_role_from_token(token)
        if role == UserRole.ADMIN:
            # Allow admin action
            pass
    """
    payload = verify_token(token, expected_type="access")
    if payload:
        try:
            return UserRole(payload["role"])
        except (ValueError, KeyError):
            return None
    return None