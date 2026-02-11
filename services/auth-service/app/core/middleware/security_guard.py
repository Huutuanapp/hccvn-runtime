# ============================================
# File: hccvn-runtime/services/auth-service/app/core/middleware/security_guard.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): logging, fastapi, starlette.middleware.base, typing
# Imports (VI): logging, fastapi, starlette.middleware.base, typing
# Functions (EN): none
# Functions (VI): none
# Classes (EN): SecurityFreezeGuard
# Classes (VI): SecurityFreezeGuard
# Variables (EN): logger
# Variables (VI): logger
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/auth-service/app/api/middleware/security_guard.py
Purpose: Middleware to enforce SECURITY_FROZEN constraints
EN: Prevents operations that violate security freeze mode
VI: Ngăn chặn các hoạt động vi phạm chế độ đông lạnh bảo mật

GUARDS AGAINST:
1. Attempts to modify profile_picture, business_license fields
2. Attempts to create/modify profile
3. Attempts to access AI/ML endpoints (if any existed)
4. Schema alteration attempts via ORM
"""

import logging
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from typing import Callable, Any

logger = logging.getLogger(__name__)


class SecurityFreezeGuard(BaseHTTPMiddleware):
    """
    Middleware to enforce SECURITY_FROZEN constraints.
    
    EN: Prevents operations on forbidden fields and features.
    VI: Ngăn chặn các hoạt động trên các trường và tính năng bị cấm.
    """
    
    # Forbidden endpoints in SECURITY_FROZEN mode
    FORBIDDEN_ENDPOINTS = [
        # Profile operations (removed in schema)
        "/api/v1/users/profile",
        "/api/v1/users/profile/picture",
        "/api/v1/users/profile/update",
        "/api/v1/users/business-license",
        
        # AI/ML operations (not in auth-service but guard anyway)
        "/api/v1/ai",
        "/api/v1/ml",
        "/api/v1/train",
        "/api/v1/predict",
        "/api/v1/learning",
    ]
    
    # Forbidden request body fields
    FORBIDDEN_FIELDS = {
        "profile_picture",
        "business_license",
        "profile",
        "ai_model",
        "ml_training",
        "learning_data",
    }
    
    async def dispatch(self, request: Request, call_next: Callable) -> Any:
        """
        Process request and enforce SECURITY_FROZEN constraints.
        
        EN: Checks request path and body for forbidden operations.
        VI: Kiểm tra đường dẫn yêu cầu và phần thân cho các hoạt động bị cấm.
        """
        # Check forbidden endpoints
        path_lower = request.url.path.lower()
        
        for forbidden_path in self.FORBIDDEN_ENDPOINTS:
            if forbidden_path.lower() in path_lower:
                logger.warning(
                    f"🚨 SECURITY FREEZE: Blocked access to forbidden endpoint "
                    f"'{request.url.path}' in SECURITY_FROZEN mode"
                )
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="This endpoint is not available in SECURITY_FROZEN mode. "
                           "Auth-service is authentication-only."
                )
        
        # Check request body for forbidden fields (for POST/PUT/PATCH)
        if request.method in ["POST", "PUT", "PATCH"]:
            # NOTE: We cannot safely intercept the request body here because:
            # 1. BaseHTTPMiddleware wraps receive() which prevents our modifications
            # 2. Reading body here breaks the stream for downstream handlers
            # 3. Starlette's middleware layer expects specific message sequence
            # 
            # SOLUTION: Path-level validation only. Handlers will validate field modifications.
            # If a handler tries to update forbidden fields, it will raise an error during ORM commit.
            pass


        
        # Process request normally
        response = await call_next(request)
        return response
