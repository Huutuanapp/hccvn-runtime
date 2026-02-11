# ============================================
# File: hccvn-runtime/services/data-ingestion-service/app/core/deps.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): jwt, typing, datetime, fastapi, sqlalchemy.orm, app.core.config, app.core.database
# Imports (VI): jwt, typing, datetime, fastapi, sqlalchemy.orm, app.core.config, app.core.database
# Functions (EN): get_user_id_from_jwt, get_current_user_id, get_current_db
# Functions (VI): get_user_id_from_jwt, get_current_user_id, get_current_db
# Classes (EN): none
# Classes (VI): none
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: app/core/deps.py
Purpose: Dependency injection functions for FastAPI (JWT extraction, DB sessions)
EN: Extracts pre-verified identity from gateway-forwarded JWT
VI: Trích xuất định danh đã được gateway xác thực từ JWT
"""

import jwt
from typing import Generator, Optional
from datetime import datetime

from fastapi import Depends, HTTPException, status, Header
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import SessionLocal, get_db, update_pool_metrics


def get_user_id_from_jwt(authorization: Optional[str] = Header(None)) -> str:
    """
    EN: Extract user_id from gateway-verified JWT (NO VERIFICATION - gateway already verified)
    VI: Trích xuất user_id từ JWT đã được gateway xác thực (KHÔNG XÁC THỰC LẠI)
    
    GOVERNED_BY: runtime/auth_context.contract.md Section 3
    - Gateway is single trust boundary
    - Gateway verifies JWT RS256 using JWKS
    - Business services receive pre-verified tokens
    - Business services extract claims WITHOUT re-verification
    
    Args:
        authorization: Authorization header (Bearer <token>) already verified by gateway
        
    Returns:
        user_id (UUID string) from JWT "sub" claim
        
    Raises:
        HTTPException: If token is missing or malformed (gateway should prevent this)
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid Authorization header",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = authorization.split(" ")[1]

    try:
        # EN: Extract claims WITHOUT verification (gateway already verified RS256 + JWKS)
        # VI: Trích xuất claims mà KHÔNG xác thực (gateway đã verify RS256 + JWKS)
        # Use verify=False to skip signature verification - trust gateway
        payload = jwt.decode(token, options={"verify_signature": False})
        user_id: str = payload.get("sub")

        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid JWT: missing 'sub' claim",
            )

        return user_id

    except jwt.DecodeError as e:
        # Malformed token (should never happen if gateway is functioning)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Malformed JWT: {str(e)}",
        )


# Dependency shortcuts
def get_current_user_id(authorization: str = Depends(get_user_id_from_jwt)) -> str:
    """EN: FastAPI dependency to extract current user_id from JWT"""
    return authorization


def get_current_db(db: Session = Depends(get_db)) -> Session:
    """EN: FastAPI dependency to inject database session"""
    return db