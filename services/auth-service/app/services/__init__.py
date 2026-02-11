# ============================================
# File: hccvn-runtime/services/auth-service/app/services/__init__.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): password_service, jwt_service, email_service, otp_service
# Imports (VI): password_service, jwt_service, email_service, otp_service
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
Services module for authentication business logic.

EN: Password hashing, JWT tokens, email delivery, TOTP 2FA
VI: Băm mật khẩu, token JWT, gửi email, TOTP 2FA
"""

from app.services.password_service import hash_password, verify_password, validate_password_strength
from app.services.jwt_service import create_access_token, create_refresh_token, verify_token
from app.services.email_service import send_activation_email, send_password_reset_email
from app.services.otp_service import TOTPService

__all__ = [
    "hash_password",
    "verify_password",
    "validate_password_strength",
    "create_access_token",
    "create_refresh_token",
    "verify_token",
    "send_activation_email",
    "send_password_reset_email",
    "TOTPService",
]