# ============================================
# File: hccvn-runtime/services/auth-service/app/schemas/admin_schemas.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pydantic, typing, datetime
# Imports (VI): pydantic, typing, datetime
# Functions (EN): none
# Functions (VI): none
# Classes (EN): AuthUserView, UserListItem, AdminCreateUserRequest, AdminCreateUserResponse, AdminUpdateRoleRequest, AdminUpdateRoleResponse, AdminLockUserRequest, AdminLockUserResponse, AdminListUsersResponse, AuditLogItem, AdminAuditLogsResponse
# Classes (VI): AuthUserView, UserListItem, AdminCreateUserRequest, AdminCreateUserResponse, AdminUpdateRoleRequest, AdminUpdateRoleResponse, AdminLockUserRequest, AdminLockUserResponse, AdminListUsersResponse, AuditLogItem, AdminAuditLogsResponse
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
Admin Schemas (FINAL – AUTH-ONLY)

EN:
- Admin-only schemas for AUTH operations.
- No profile / business data.
- No model imports, pure DTO.

VI:
- Schema cho ADMIN trong auth-service.
- Chỉ phục vụ xác thực & phân quyền.
- KHÔNG chứa dữ liệu nghiệp vụ người dùng.
"""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime


# =========================
# COMMON AUTH USER VIEW
# =========================

class AuthUserView(BaseModel):
    """
    Minimal auth user representation.
    """
    id: int
    email: EmailStr
    role: str
    is_active: bool
    created_at: Optional[datetime] = None


class UserListItem(BaseModel):
    """
    EN: Lightweight user item for listings.
    VI: Bản ghi người dùng gọn nhẹ cho danh sách.
    """
    id: int
    email: EmailStr
    role: str
    is_active: bool
    created_at: Optional[datetime] = None


# =========================
# ADMIN: CREATE USER
# =========================

class AdminCreateUserRequest(BaseModel):
    email: EmailStr = Field(..., description="User email")
    role: str = Field(..., description="User role (auth-service only)")
    auto_activate: bool = Field(
        False,
        description="Auto activate user without email verification",
    )


class AdminCreateUserResponse(BaseModel):
    success: bool
    message: str
    user: AuthUserView
    temporary_password: Optional[str] = Field(
        None,
        description="Temporary password (admin-created users only)",
    )


# =========================
# ADMIN: UPDATE ROLE
# =========================

class AdminUpdateRoleRequest(BaseModel):
    user_id: int = Field(..., description="Target user ID")
    new_role: str = Field(..., description="New role")
    reason: str = Field(..., min_length=10, description="Audit reason")


class AdminUpdateRoleResponse(BaseModel):
    success: bool
    message: str
    user: AuthUserView
    audit: Optional[dict] = None


# =========================
# ADMIN: LOCK / UNLOCK USER
# =========================

class AdminLockUserRequest(BaseModel):
    locked: bool = Field(..., description="True = lock, False = unlock")
    reason: str = Field(..., min_length=10, description="Audit reason")


class AdminLockUserResponse(BaseModel):
    success: bool
    message: str
    user: AuthUserView


# =========================
# ADMIN: LIST USERS (AUTH-ONLY)
# =========================

class AdminListUsersResponse(BaseModel):
    success: bool
    total: int
    users: List[AuthUserView]


# =========================
# ADMIN: AUDIT LOG (VIEW-ONLY)
# =========================

class AuditLogItem(BaseModel):
    id: int
    action_type: str
    target_user_id: int
    performed_by_user_id: int
    reason: str
    created_at: datetime


class AdminAuditLogsResponse(BaseModel):
    success: bool
    total: int
    logs: List[AuditLogItem]