# ============================================
# File: hccvn-runtime/services/auth-service/app/schemas/auth_schemas.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pydantic, datetime, typing
# Imports (VI): pydantic, datetime, typing
# Functions (EN): none
# Functions (VI): none
# Classes (EN): UserRegisterRequest, UserRegisterResponse, UserLoginRequest, UserLoginResponse, RefreshTokenRequest, RefreshTokenResponse, UserProfileResponse, Enable2FARequest, Enable2FAResponse, Verify2FARequest, Verify2FAResponse, Disable2FARequest, Disable2FAResponse
# Classes (VI): UserRegisterRequest, UserRegisterResponse, UserLoginRequest, UserLoginResponse, RefreshTokenRequest, RefreshTokenResponse, UserProfileResponse, Enable2FARequest, Enable2FAResponse, Verify2FARequest, Verify2FAResponse, Disable2FARequest, Disable2FAResponse
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
Auth Schemas (FINAL – SECURITY-FROZEN)

EN:
- Pure DTO schemas for auth-service.
- NO business logic, NO service imports.
- Aligned with RS256 + Gateway-first architecture.

VI:
- Schema DTO thuần cho auth-service.
- KHÔNG chứa logic nghiệp vụ.
- Phù hợp kiến trúc RS256 + Gateway-first.
"""

from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional


# =========================
# REGISTER
# =========================

class UserRegisterRequest(BaseModel):
    email: EmailStr = Field(..., description="User email (unique)")
    password: str = Field(..., min_length=8, description="Plain password")


class UserRegisterResponse(BaseModel):
    success: bool
    message: str
    user: dict


# =========================
# LOGIN
# =========================

class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserLoginResponse(BaseModel):
    access_token: str = Field(..., description="RS256 JWT access token")
    refresh_token: str = Field(..., description="Refresh token")
    token_type: str = Field("bearer", description="Token type")
    user: dict


# =========================
# REFRESH TOKEN
# =========================

class RefreshTokenRequest(BaseModel):
    refresh_token: str


class RefreshTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# =========================
# PROFILE (INTERNAL)
# =========================

class UserProfileResponse(BaseModel):
    id: int
    email: EmailStr
    role: str
    is_active: bool
    created_at: datetime


# =========================
# 2FA (ADMIN – INTERNAL)
# =========================

class Enable2FARequest(BaseModel):
    pass


class Enable2FAResponse(BaseModel):
    secret: str
    qr_code: str
    backup_codes: list[str] = Field(..., description="8 backup recovery codes (plaintext, single-view only)")


class Verify2FARequest(BaseModel):
    code: str = Field(..., min_length=6, max_length=6)


class Verify2FAResponse(BaseModel):
    success: bool
    message: str


class Disable2FARequest(BaseModel):
    pass


class Disable2FAResponse(BaseModel):
    success: bool
    message: str