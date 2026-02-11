# ============================================
# File: hccvn-runtime/services/auth-service/app/core/guards.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): logging, functools, typing, app.core.config
# Imports (VI): logging, functools, typing, app.core.config
# Functions (EN): guard_frozen_mode, guard_schema_modification, guard_profile_access, guard_ai_access
# Functions (VI): guard_frozen_mode, guard_schema_modification, guard_profile_access, guard_ai_access
# Classes (EN): FrozenModeError, SecurityGuards
# Classes (VI): FrozenModeError, SecurityGuards
# Variables (EN): logger, F
# Variables (VI): logger, F
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/auth-service/app/core/guards.py
Purpose: Security guards to prevent modifications in SECURITY_FROZEN mode
EN: Runtime guards that enforce immutability constraints
VI: Các guard thời gian chạy để thực thi các ràng buộc bất biến

GUARD FUNCTIONS:
1. guard_feature_changes() - Prevent new features
2. guard_schema_changes() - Prevent schema modifications
3. guard_profile_operations() - Prevent profile access
4. guard_ai_operations() - Prevent AI/ML execution

All guards raise RuntimeError with clear message if frozen mode is active.
"""

import logging
from functools import wraps
from typing import Callable, Any, TypeVar
from app.core.config import get_settings

logger = logging.getLogger(__name__)

F = TypeVar('F', bound=Callable[..., Any])


class FrozenModeError(RuntimeError):
    """
    Exception raised when attempting to modify auth-service in SECURITY_FROZEN mode.
    
    EN: Indicates operation is not allowed in frozen mode.
    VI: Chỉ ra hoạt động không được phép ở chế độ đông lạnh.
    """
    pass


class SecurityGuards:
    """
    Collection of security guards for SECURITY_FROZEN mode.
    
    EN: Prevents modifications and feature additions when service is frozen.
    VI: Ngăn chặn sửa đổi và thêm tính năng khi dịch vụ đã đông lạnh.
    """
    
    @staticmethod
    def guard_feature_changes() -> None:
        """
        Guard against feature changes in SECURITY_FROZEN mode.
        
        EN: Raises FrozenModeError if any attempt to add features while frozen.
        VI: Nâng cao FrozenModeError nếu cố gắng thêm tính năng khi đông lạnh.
        
        Raises:
            FrozenModeError: If AUTH_SERVICE_MODE is SECURITY_FROZEN
        """
        settings = get_settings()
        
        if settings.AUTH_SERVICE_MODE == "SECURITY_FROZEN":
            logger.error(
                "🚨 SECURITY GUARD: Attempted feature change in SECURITY_FROZEN mode"
            )
            raise FrozenModeError(
                "Auth-service is frozen in SECURITY_FROZEN mode.\n\n"
                "❌ Feature changes are not allowed.\n"
                "❌ No new endpoints can be added.\n"
                "❌ No new business logic can be implemented.\n\n"
                "✅ SOLUTION: Auth-service is authentication-only.\n"
                "✅ All feature requests should be routed to other services:\n"
                "   - Profiles → user-service\n"
                "   - Documents → data-ingestion-service\n"
                "   - AI workflows → ai-procedure-service\n"
                "   - Business licenses → business-licensing-service\n"
            )
    
    @staticmethod
    def guard_schema_changes() -> None:
        """
        Guard against schema modifications in SECURITY_FROZEN mode.
        
        EN: Raises FrozenModeError if attempting to modify database schema.
        VI: Nâng cao FrozenModeError nếu cố gắng sửa đổi schema cơ sở dữ liệu.
        
        Raises:
            FrozenModeError: If ALLOW_SCHEMA_CHANGES is not True
        """
        settings = get_settings()
        
        if not settings.ALLOW_SCHEMA_CHANGES:
            logger.error(
                "🚨 SECURITY GUARD: Attempted schema change with ALLOW_SCHEMA_CHANGES=False"
            )
            raise FrozenModeError(
                "Schema modifications are not allowed in SECURITY_FROZEN mode.\n\n"
                "❌ Cannot create migrations\n"
                "❌ Cannot modify user table\n"
                "❌ Cannot add/remove columns\n\n"
                "ℹ️  Auth-service schema is frozen:\n"
                "   - users table (authentication only)\n"
                "   - No profile fields\n"
                "   - No business logic columns\n\n"
                "If schema change is absolutely necessary:\n"
                "   1. Submit security review\n"
                "   2. Get team approval\n"
                "   3. Update ALLOW_SCHEMA_CHANGES=true\n"
                "   4. Create explicit migration with clear reasoning\n"
            )
    
    @staticmethod
    def guard_profile_operations() -> None:
        """
        Guard against profile operations in SECURITY_FROZEN mode.
        
        EN: Raises FrozenModeError if attempting profile field access.
        VI: Nâng cao FrozenModeError nếu cố gắng truy cập trường hồ sơ.
        
        Raises:
            FrozenModeError: If ALLOW_PROFILE_FIELDS is not True
        """
        settings = get_settings()
        
        if not settings.ALLOW_PROFILE_FIELDS:
            logger.error(
                "🚨 SECURITY GUARD: Attempted profile operation with ALLOW_PROFILE_FIELDS=False"
            )
            raise FrozenModeError(
                "Profile operations are not allowed in auth-service.\n\n"
                "❌ Cannot access user profiles\n"
                "❌ Cannot store profile pictures\n"
                "❌ Cannot manage business licenses\n"
                "❌ Cannot update user metadata\n\n"
                "✅ SOLUTION: Use user-service instead\n"
                "   - user-service/api/profiles/* → Profile management\n"
                "   - user-service handles all user profile data\n"
                "   - auth-service handles authentication only\n\n"
                "Boundary is intentional:\n"
                "   - Auth isolation: Prevents data leakage\n"
                "   - Separation of concerns: Clear responsibilities\n"
                "   - Security freeze: Immutable boundaries\n"
            )
    
    @staticmethod
    def guard_ai_operations() -> None:
        """
        Guard against AI/ML operations in SECURITY_FROZEN mode.
        
        EN: Raises FrozenModeError if attempting AI/ML execution.
        VI: Nâng cao FrozenModeError nếu cố gắng thực hiện AI/ML.
        
        Raises:
            FrozenModeError: If ALLOW_AI_LOGIC is not True
        """
        settings = get_settings()
        
        if not settings.ALLOW_AI_LOGIC:
            logger.error(
                "🚨 SECURITY GUARD: Attempted AI operation with ALLOW_AI_LOGIC=False"
            )
            raise FrozenModeError(
                "AI/ML operations are not allowed in auth-service.\n\n"
                "❌ Cannot execute inference\n"
                "❌ Cannot run training jobs\n"
                "❌ Cannot store model data\n"
                "❌ Cannot access learning pipelines\n\n"
                "✅ SOLUTION: Use appropriate service\n"
                "   - data-ingestion-service: Document processing, classification\n"
                "   - ai-procedure-service: Procedure workflows\n"
                "   - user-service: Confidence scoring (rule-based)\n\n"
                "Auth-service is authentication-only:\n"
                "   - No inference\n"
                "   - No learning\n"
                "   - No model training\n"
                "   - No business logic\n"
            )
    
    @staticmethod
    def guard_all() -> None:
        """
        Guard all frozen mode constraints.
        
        EN: Validates all security constraints are active.
        VI: Xác thực rằng tất cả các ràng buộc bảo mật đang hoạt động.
        
        Raises:
            FrozenModeError: If any constraint is violated
        """
        try:
            SecurityGuards.guard_feature_changes()
        except FrozenModeError:
            # Expected - let it propagate
            raise
        
        try:
            SecurityGuards.guard_schema_changes()
        except FrozenModeError:
            # Expected - let it propagate
            raise
        
        try:
            SecurityGuards.guard_profile_operations()
        except FrozenModeError:
            # Expected - let it propagate
            raise
        
        try:
            SecurityGuards.guard_ai_operations()
        except FrozenModeError:
            # Expected - let it propagate
            raise


def guard_frozen_mode(func: F) -> F:
    """
    Decorator to guard a function from execution in SECURITY_FROZEN mode.
    
    EN: Prevents function execution if auth-service is frozen.
    VI: Ngăn chặn thực hiện hàm nếu dịch vụ xác thực đã đông lạnh.
    
    Args:
        func: Function to guard
        
    Returns:
        Wrapped function that raises FrozenModeError if frozen
        
    Example:
        @guard_frozen_mode
        def create_new_endpoint():
            # This will raise FrozenModeError if frozen
            pass
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        settings = get_settings()
        
        if settings.AUTH_SERVICE_MODE == "SECURITY_FROZEN":
            logger.error(
                f"🚨 SECURITY GUARD: Attempted execution of {func.__name__} "
                f"in SECURITY_FROZEN mode"
            )
            raise FrozenModeError(
                f"Function '{func.__name__}' cannot be executed in SECURITY_FROZEN mode.\n\n"
                f"Auth-service is frozen and does not support feature additions.\n\n"
                f"If this is a necessary operation:\n"
                f"  1. Review the SECURITY_FROZEN policy\n"
                f"  2. Update ALLOW_* settings in environment\n"
                f"  3. Restart auth-service\n"
                f"  4. Rerun operation\n"
            )
        
        # If not frozen, execute normally
        return func(*args, **kwargs)
    
    return wrapper


def guard_schema_modification(func: F) -> F:
    """
    Decorator to guard schema modification functions.
    
    EN: Prevents database schema changes in SECURITY_FROZEN mode.
    VI: Ngăn chặn thay đổi schema cơ sở dữ liệu ở chế độ SECURITY_FROZEN.
    
    Args:
        func: Database operation function
        
    Returns:
        Wrapped function that validates schema guards
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        SecurityGuards.guard_schema_changes()
        return func(*args, **kwargs)
    
    return wrapper


def guard_profile_access(func: F) -> F:
    """
    Decorator to guard profile field access.
    
    EN: Prevents profile field operations in SECURITY_FROZEN mode.
    VI: Ngăn chặn hoạt động trường hồ sơ ở chế độ SECURITY_FROZEN.
    
    Args:
        func: Profile operation function
        
    Returns:
        Wrapped function that validates profile guards
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        SecurityGuards.guard_profile_operations()
        return func(*args, **kwargs)
    
    return wrapper


def guard_ai_access(func: F) -> F:
    """
    Decorator to guard AI/ML operations.
    
    EN: Prevents AI/ML execution in SECURITY_FROZEN mode.
    VI: Ngăn chặn thực hiện AI/ML ở chế độ SECURITY_FROZEN.
    
    Args:
        func: AI/ML operation function
        
    Returns:
        Wrapped function that validates AI guards
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        SecurityGuards.guard_ai_operations()
        return func(*args, **kwargs)
    
    return wrapper


# ========== EXAMPLE USAGE ==========
"""
Use guards to prevent unauthorized operations:

Example 1: Guard a function
    @guard_frozen_mode
    def add_new_endpoint():
        # Raises FrozenModeError if frozen
        pass

Example 2: Guard at runtime
    def process_user_request(user_id):
        SecurityGuards.guard_feature_changes()  # Will raise if frozen
        # Continue with operation
        return process_user(user_id)

Example 3: Specific guard
    def add_profile_field():
        SecurityGuards.guard_profile_operations()
        # Will raise if ALLOW_PROFILE_FIELDS=False
        db.add_column('users', 'profile_picture', String)

Example 4: Check all constraints
    def validate_system():
        SecurityGuards.guard_all()  # Validates all 4 constraints
        return "System is properly frozen"

Example 5: Catch guard exceptions
    try:
        SecurityGuards.guard_feature_changes()
    except FrozenModeError as e:
        logger.error(f"Cannot add feature: {e}")
        return {"error": "Service is frozen", "status": 403}
"""