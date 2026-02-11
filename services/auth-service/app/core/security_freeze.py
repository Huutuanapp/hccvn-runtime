# ============================================
# File: hccvn-runtime/services/auth-service/app/core/security_freeze.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): logging, typing, app.core.config
# Imports (VI): logging, typing, app.core.config
# Functions (EN): enforce_security_freeze
# Functions (VI): enforce_security_freeze
# Classes (EN): SecurityFreezeValidator
# Classes (VI): SecurityFreezeValidator
# Variables (EN): logger
# Variables (VI): logger
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
⚠️ SECURITY FREEZE – DO NOT USE

EN:
- This module is LEGACY and MUST NOT be used.
- Any import from this file is a SECURITY VIOLATION.

VI:
- Module này là DI SẢN, TUYỆT ĐỐI KHÔNG ĐƯỢC DÙNG.
- Import file này là VI PHẠM BẢO MẬT.
"""

raise RuntimeError(
    "SECURITY_FREEZE: This module is deprecated and must not be used."
)

"""
File: services/auth-service/app/core/security_freeze.py
Purpose: Security Freeze enforcement for auth-service
EN: Validates and enforces SECURITY_FROZEN mode constraints
VI: Xác thực và thực thi các ràng buộc chế độ SECURITY_FROZEN

SECURITY FREEZE CONSTRAINTS:
1. No schema changes (ALLOW_SCHEMA_CHANGES = False)
2. No profile fields (ALLOW_PROFILE_FIELDS = False)
3. No AI logic (ALLOW_AI_LOGIC = False)

These constraints are immutable and enforced on startup.
"""

import logging
from typing import Tuple
from app.core.config import Settings

logger = logging.getLogger(__name__)


class SecurityFreezeValidator:
    """
    Validates and enforces security freeze constraints.
    
    EN: Ensures auth-service operates in read-only isolation mode.
    VI: Đảm bảo dịch vụ xác thực hoạt động trong chế độ cách ly chỉ đọc.
    """
    
    FROZEN_CONSTRAINTS = {
        "AUTH_SERVICE_MODE": "SECURITY_FROZEN",
        "ALLOW_SCHEMA_CHANGES": False,
        "ALLOW_PROFILE_FIELDS": False,
        "ALLOW_AI_LOGIC": False,
    }
    
    @staticmethod
    def validate(settings: Settings) -> Tuple[bool, str]:
        """
        Validate security freeze constraints.
        
        EN: Checks that all SECURITY_FROZEN constraints are enforced.
        VI: Kiểm tra rằng tất cả các ràng buộc SECURITY_FROZEN được thực thi.
        
        Args:
            settings: Application settings object
            
        Returns:
            Tuple[bool, str]: (is_valid, error_message)
                - is_valid: True if all constraints are met
                - error_message: Description of first violation found
        """
        errors = []
        
        # Check AUTH_SERVICE_MODE
        if settings.AUTH_SERVICE_MODE != SecurityFreezeValidator.FROZEN_CONSTRAINTS["AUTH_SERVICE_MODE"]:
            errors.append(
                f"AUTH_SERVICE_MODE must be 'SECURITY_FROZEN' (got '{settings.AUTH_SERVICE_MODE}')"
            )
        
        # Check ALLOW_SCHEMA_CHANGES
        if settings.ALLOW_SCHEMA_CHANGES != SecurityFreezeValidator.FROZEN_CONSTRAINTS["ALLOW_SCHEMA_CHANGES"]:
            errors.append(
                f"ALLOW_SCHEMA_CHANGES must be False for SECURITY_FROZEN mode "
                f"(got {settings.ALLOW_SCHEMA_CHANGES})"
            )
        
        # Check ALLOW_PROFILE_FIELDS
        if settings.ALLOW_PROFILE_FIELDS != SecurityFreezeValidator.FROZEN_CONSTRAINTS["ALLOW_PROFILE_FIELDS"]:
            errors.append(
                f"ALLOW_PROFILE_FIELDS must be False for SECURITY_FROZEN mode "
                f"(got {settings.ALLOW_PROFILE_FIELDS})"
            )
        
        # Check ALLOW_AI_LOGIC
        if settings.ALLOW_AI_LOGIC != SecurityFreezeValidator.FROZEN_CONSTRAINTS["ALLOW_AI_LOGIC"]:
            errors.append(
                f"ALLOW_AI_LOGIC must be False for SECURITY_FROZEN mode "
                f"(got {settings.ALLOW_AI_LOGIC})"
            )
        
        if errors:
            return False, "; ".join(errors)
        
        return True, "All security freeze constraints satisfied"
    
    @staticmethod
    def log_frozen_status(settings: Settings) -> None:
        """
        Log security freeze status on startup.
        
        EN: Prints frozen mode status and constraints.
        VI: In trạng thái chế độ đông lạnh và các ràng buộc.
        """
        logger.info("=" * 70)
        logger.info("🔒 SECURITY FREEZE STATUS - Auth Service")
        logger.info("=" * 70)
        logger.info(f"Mode: {settings.AUTH_SERVICE_MODE}")
        logger.info(f"  ✅ Schema changes: {settings.ALLOW_SCHEMA_CHANGES}")
        logger.info(f"  ✅ Profile fields: {settings.ALLOW_PROFILE_FIELDS}")
        logger.info(f"  ✅ AI logic: {settings.ALLOW_AI_LOGIC}")
        logger.info("=" * 70)
        logger.info("Auth-service is isolated: Authentication only, no business logic")
        logger.info("=" * 70)


def enforce_security_freeze(settings: Settings) -> None:
    """
    Enforce security freeze on application startup.
    
    EN: Validates all constraints and raises exception if violated.
    VI: Xác thực tất cả các ràng buộc và nâng cao ngoại lệ nếu bị vi phạm.
    
    Args:
        settings: Application settings object
        
    Raises:
        RuntimeError: If any security freeze constraint is violated
    """
    is_valid, message = SecurityFreezeValidator.validate(settings)
    
    if not is_valid:
        logger.error("🚨 SECURITY FREEZE VIOLATION DETECTED")
        logger.error(f"Error: {message}")
        raise RuntimeError(
            f"❌ Security freeze constraint violation in auth-service:\n"
            f"{message}\n\n"
            f"SOLUTION: Verify environment variables match SECURITY_FROZEN constraints:\n"
            f"  AUTH_SERVICE_MODE=SECURITY_FROZEN\n"
            f"  ALLOW_SCHEMA_CHANGES=false\n"
            f"  ALLOW_PROFILE_FIELDS=false\n"
            f"  ALLOW_AI_LOGIC=false\n"
        )
    
    # Log success
    SecurityFreezeValidator.log_frozen_status(settings)