# ============================================
# File: hccvn-runtime/services/user-service/app/core/deps.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, uuid
# Imports (VI): fastapi, uuid
# Functions (EN): get_current_user_id, get_current_db_session
# Functions (VI): get_current_user_id, get_current_db_session
# Classes (EN): none
# Classes (VI): none
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/user-service/app/core/deps.py
"""
Purpose:
EN: Dependencies to extract identity injected by Gateway.
VI: Phụ thuộc lấy identity do Gateway gắn vào request.

SECURITY:
- NO JWT decoding here.
- Trust Gateway as single auth boundary.
"""

from fastapi import Request, HTTPException, status
from uuid import UUID


def get_current_user_id(request: Request) -> UUID:
    """
    EN:
    - Extract user_id injected by Gateway (request.state.user).
    - Fail if missing (misconfigured gateway).

    VI:
    - Lấy user_id do Gateway gắn vào.
    - Lỗi nếu thiếu (Gateway cấu hình sai).
    """
    user = getattr(request.state, "user", None)
    if not user or not user.get("sub"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authenticated user context",
        )

    try:
        return UUID(user["sub"])
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user identifier",
        )


def get_current_db_session(request: Request):
    """
    EN: Placeholder for DB session dependency (not yet implemented).
    VI: Giữ chỗ cho dependency session DB (chưa triển khai).
    """
    # TODO: Implement actual DB session injection
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Database session dependency not implemented"
    )