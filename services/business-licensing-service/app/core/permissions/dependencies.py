# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/core/permissions/dependencies.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, fastapi, app.core.permissions.matrix, app.services.state_machine_service, app.core.authentication
# Imports (VI): typing, fastapi, app.core.permissions.matrix, app.services.state_machine_service, app.core.authentication
# Functions (EN): _extract_bearer_token, _normalize_role, get_current_role, enforce_permission, role_to_actor
# Functions (VI): _extract_bearer_token, _normalize_role, get_current_role, enforce_permission, role_to_actor
# Classes (EN): none
# Classes (VI): none
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
Permission dependencies for FastAPI.
Phụ thuộc phân quyền cho FastAPI.
"""

from typing import Optional

from fastapi import Header, HTTPException, status

from app.core.permissions.matrix import Role, Action, is_action_allowed, ROLE_ACTOR_MAP
from app.services.state_machine_service import ProcedureStatus, ActorType
from app.core.authentication import authenticate_with_fallback, get_authentication_strategy


def _extract_bearer_token(authorization: Optional[str]) -> Optional[str]:
    if not authorization:
        return None
    parts = authorization.split(" ", 1)
    if len(parts) == 2 and parts[0].lower() == "bearer":
        return parts[1].strip()
    return authorization.strip()


def _normalize_role(role_value: str) -> str:
    role_upper = role_value.upper()
    role_map = {
        "USER": "USER",
        "OFFICER": "OFFICER",
        "REVIEWER": "REVIEWER",
        "ADMIN": "ADMIN",
        "SYSTEM": "SYSTEM",
        "SERVICE": "SYSTEM",
    }
    return role_map.get(role_upper, role_upper)


def get_current_role(
    x_role: str = Header(default="USER"),
    authorization: Optional[str] = Header(default=None, alias="Authorization"),
) -> Role:
    """
    Extract current role from header.
    Lấy vai trò hiện tại từ header.
    """
    token = _extract_bearer_token(authorization)
    strategy = get_authentication_strategy()
    resolved_role = authenticate_with_fallback(
        token=token,
        header_role=x_role,
        strategy=strategy,
    )

    if not resolved_role:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"message": "Unauthorized", "code": "UNAUTHORIZED"},
        )

    normalized_role = _normalize_role(resolved_role)
    try:
        return Role(normalized_role)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"message": f"Invalid role: {normalized_role}", "code": "INVALID_ROLE"}
        )


def enforce_permission(action: Action, role: Role, status: Optional[str] = None):
    """
    Enforce permission for action and role; raise HTTP 403 if not allowed.
    Thực thi phân quyền cho hành động và vai trò; trả HTTP 403 nếu không được phép.
    """
    normalized_status = None
    if status is not None:
        try:
            normalized_status = ProcedureStatus(status)
        except ValueError:
            # If status is unknown, treat as forbidden to be safe
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={"message": "Permission denied (invalid status)", "code": "PERMISSION_DENIED"}
            )

    if not is_action_allowed(role, action, normalized_status):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "message": "Permission denied for action",
                "code": "PERMISSION_DENIED",
                "role": role.value,
                "action": action.value,
                "status": status,
            },
        )


def role_to_actor(role: Role) -> ActorType:
    """
    Map role to actor type for state machine.
    Ánh xạ vai trò sang loại tác nhân cho máy trạng thái.

    TODO (PHASE 13): Lock actor to role-mapped value; remove client override in API.
    Currently clients can pass actor field in requests to override this mapping.
    Future: Accept only header-derived role → actor mapping.
    """
    return ROLE_ACTOR_MAP.get(role, ActorType.HUMAN)