# ============================================
# File: hccvn-runtime/services/user-service/app/api/v1/routers/users.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, fastapi.responses, sqlalchemy.orm, uuid, app.core.deps, app.services.user_service, app.schemas.user
# Imports (VI): fastapi, fastapi.responses, sqlalchemy.orm, uuid, app.core.deps, app.services.user_service, app.schemas.user
# Functions (EN): _error, _get_auth_context, get_current_user_profile, update_user_profile, get_ai_context
# Functions (VI): _error, _get_auth_context, get_current_user_profile, update_user_profile, get_ai_context
# Classes (EN): none
# Classes (VI): none
# Variables (EN): router
# Variables (VI): router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# =========================================================
# File Path: services/user-service/app/api/v1/routers/users.py
# =========================================================
"""
User Router (C4-1 FINAL)

EN:
- User identity–centric APIs.
- Profile, preferences, AI context (READ-ONLY).
- No AI governance, no model, no dataset logic.

VI:
- API tập trung vào người dùng.
- Hồ sơ, tùy chọn, ngữ cảnh AI (CHỈ ĐỌC).
- KHÔNG chứa logic quản trị AI.
"""

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from uuid import UUID

from app.core.deps import get_current_db_session
from app.services.user_service import UserService
from app.schemas.user import (
    UserProfileResponse,
    UserProfileUpdate,
    AIContextResponse,
)

router = APIRouter(
    prefix="/api/v1/users",
    tags=["users"],
)


def _error(status_code: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={"error": {"code": code, "message": message}},
    )


def _get_auth_context(request: Request):
    return getattr(request.state, "auth_ctx", None)


@router.get(
    "/me",
    response_model=UserProfileResponse,
    summary="EN: Get current user profile | VI: Lấy hồ sơ người dùng",
)
def get_current_user_profile(
    request: Request,
    db: Session = Depends(get_current_db_session),
):
    auth_ctx = _get_auth_context(request)
    if not auth_ctx:
        return _error(401, "UNAUTHORIZED", "Missing authenticated context")
    if auth_ctx.subject_type != "user":
        return _error(403, "FORBIDDEN", "Invalid subject type")

    try:
        user_id = UUID(str(auth_ctx.subject_id))
    except Exception:
        return _error(401, "UNAUTHORIZED", "Invalid user identifier")

    try:
        service = UserService(db)
        profile = service.get_or_create_profile(user_id)
        return UserProfileResponse.from_orm(profile)
    except Exception:
        return _error(500, "INTERNAL_ERROR", "Failed to retrieve user profile")


@router.put(
    "/me/profile",
    response_model=UserProfileResponse,
    summary="EN: Update user profile | VI: Cập nhật hồ sơ người dùng",
)
def update_user_profile(
    payload: UserProfileUpdate,
    request: Request,
    db: Session = Depends(get_current_db_session),
):
    auth_ctx = _get_auth_context(request)
    if not auth_ctx:
        return _error(401, "UNAUTHORIZED", "Missing authenticated context")
    if auth_ctx.subject_type != "user":
        return _error(403, "FORBIDDEN", "Invalid subject type")

    try:
        user_id = UUID(str(auth_ctx.subject_id))
    except Exception:
        return _error(401, "UNAUTHORIZED", "Invalid user identifier")

    try:
        service = UserService(db)
        profile = service.update_profile(user_id, payload)
        return UserProfileResponse.from_orm(profile)
    except ValueError:
        return _error(404, "NOT_FOUND", "Profile not found")
    except Exception:
        return _error(500, "INTERNAL_ERROR", "Failed to update user profile")


@router.get(
    "/me/ai-context",
    response_model=AIContextResponse,
    summary="EN: Get AI context (READ-ONLY) | VI: Lấy ngữ cảnh AI (CHỈ ĐỌC)",
)
def get_ai_context(
    request: Request,
    db: Session = Depends(get_current_db_session),
):
    auth_ctx = _get_auth_context(request)
    if not auth_ctx:
        return _error(401, "UNAUTHORIZED", "Missing authenticated context")
    if auth_ctx.subject_type != "user":
        return _error(403, "FORBIDDEN", "Invalid subject type")

    try:
        user_id = UUID(str(auth_ctx.subject_id))
    except Exception:
        return _error(401, "UNAUTHORIZED", "Invalid user identifier")

    try:
        service = UserService(db)
        state = service.get_or_create_ai_learning_state(user_id)
        return AIContextResponse.from_orm(state)
    except Exception:
        return _error(500, "INTERNAL_ERROR", "Failed to retrieve AI context")