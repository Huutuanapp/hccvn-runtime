# ============================================
# File: hccvn-runtime/services/auth-service/app/services/token_issuer.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): app.core.security
# Imports (VI): app.core.security
# Functions (EN): issue_token, issue_refresh_token
# Functions (VI): issue_token, issue_refresh_token
# Classes (EN): none
# Classes (VI): none
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
Token Issuer Service (SECURITY-FROZEN)

EN:
- Define ACCESS TOKEN and REFRESH TOKEN contracts.
- Delegate cryptographic signing to core/security.

VI:
- Định nghĩa contract ACCESS TOKEN và REFRESH TOKEN.
- Việc ký crypto giao cho core/security.
"""

from app.core.security import sign_access_token, sign_refresh_token


def issue_token(user_id: str, role: str) -> str:
    """
    Issue ACCESS TOKEN (RS256).

    Contract:
    - sub   : user_id
    - role  : user role
    - type  : access

    NOTE:
    - Auth-service ONLY issues access tokens.
    - Refresh / service tokens are NOT issued here.
    """

    return sign_access_token(
        user_id=user_id,
        role=role,
        token_type="access",
    )


def issue_refresh_token(user_id: str) -> str:
    """
    Issue REFRESH TOKEN (RS256).

    Contract:
    - sub   : user_id
    - type  : refresh

    Usage:
    - Client stores in httpOnly cookie
    - Used to obtain new access tokens
    - No role information (minimal payload)
    """
    
    return sign_refresh_token(user_id=user_id)