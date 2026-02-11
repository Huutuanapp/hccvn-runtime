# ============================================
# File: hccvn-runtime/services/auth-service/app/schemas/__init__.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): auth_schemas, admin_schemas, case_schemas
# Imports (VI): auth_schemas, admin_schemas, case_schemas
# Functions (EN): none
# Functions (VI): none
# Classes (EN): none
# Classes (VI): none
# Variables (EN): __all__
# Variables (VI): __all__
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
Schemas module for request/response validation.

EN: Pydantic models for API input/output validation
VI: Mô hình Pydantic cho xác thực đầu vào/đầu ra API
"""

from app.schemas.auth_schemas import (
    UserRegisterRequest,
    UserRegisterResponse,
    UserLoginRequest,
    UserLoginResponse,
    RefreshTokenRequest,
    RefreshTokenResponse,
    UserProfileResponse,
    Enable2FARequest,
    Enable2FAResponse,
    Verify2FARequest,
    Verify2FAResponse,
    Disable2FARequest,
    Disable2FAResponse,
)

from app.schemas.admin_schemas import (
    AdminCreateUserRequest,
    AdminCreateUserResponse,
    AdminUpdateRoleRequest,
    AdminUpdateRoleResponse,
    AdminListUsersResponse,
    AuthUserView,
    UserListItem,
)

from app.schemas.case_schemas import (
    CaseCreateRequest,
    CaseResponse,
    CaseListResponse,
    DocumentCreateRequest,
    DocumentResponse,
    ExplainabilityResponse,
)

__all__ = [
    # Basic auth
    "UserRegisterRequest",
    "UserRegisterResponse",
    "UserLoginRequest",
    "UserLoginResponse",
    "RefreshTokenRequest",
    "RefreshTokenResponse",
    "UserProfileResponse",
    # 2FA (auth security feature)
    "Enable2FARequest",
    "Enable2FAResponse",
    "Verify2FARequest",
    "Verify2FAResponse",
    "Disable2FARequest",
    "Disable2FAResponse",
    # Admin features (auth/role only)
    "AdminCreateUserRequest",
    "AdminCreateUserResponse",
    "AdminUpdateRoleRequest",
    "AdminUpdateRoleResponse",
    "AdminListUsersResponse",
    "AuthUserView",
    "UserListItem",
    # Cases / documents / explainability
    "CaseCreateRequest",
    "CaseResponse",
    "CaseListResponse",
    "DocumentCreateRequest",
    "DocumentResponse",
    "ExplainabilityResponse",
]