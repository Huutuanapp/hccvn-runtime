# ============================================
# File: hccvn-runtime/services/auth-service/app/services/use_cases/register_user_use_case.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, app.models.user, app.schemas.auth_schemas, app.services
# Imports (VI): typing, app.models.user, app.schemas.auth_schemas, app.services
# Functions (EN): none
# Functions (VI): none
# Classes (EN): UserAlreadyExistsError, RegisterUserUseCase
# Classes (VI): UserAlreadyExistsError, RegisterUserUseCase
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md

USE CASE: Register User
DDD Application Layer – Orchestrates domain services & repositories, zero business logic
"""
from typing import Optional
from app.models.user import User, UserRole
from app.schemas.auth_schemas import UserRegisterRequest
from app.services import hash_password, validate_password_strength


class UserAlreadyExistsError(Exception):
    """Raised when email is already registered."""
    pass


class RegisterUserUseCase:
    """
    APPLICATION SERVICE: Register new user
    
    Responsibilities:
    - Validate input constraints
    - Check for duplicates via repository
    - Delegate password strength to domain service
    - Persist user via repository
    - Return DTO
    
    ✅ Framework-agnostic (can be tested without FastAPI)
    ✅ No direct DB access (uses injected repo)
    """
    
    def __init__(self, user_repository):
        """user_repository: injected repository abstraction"""
        self.user_repository = user_repository
    
    async def execute(self, request: UserRegisterRequest) -> dict:
        """
        Execute user registration workflow.
        
        Args:
            request: UserRegisterRequest DTO
            
        Returns:
            dict with user_id, email, role
            
        Raises:
            UserAlreadyExistsError: if email exists
            ValueError: if password strength invalid
        """
        # Validate email input
        if not request.email:
            raise ValueError("Email không được để trống")
        
        # Normalize email
        email = request.email.lower().strip()
        if not email:
            raise ValueError("Email không hợp lệ sau khi chuẩn hóa")
        
        # Check uniqueness via repository
        existing_user = await self.user_repository.find_by_email(email)
        if existing_user:
            raise UserAlreadyExistsError(f"Email {email} already registered")
        
        # Validate domain rules (password strength)
        validate_password_strength(request.password)
        
        # Hash password via domain service
        hashed_password = hash_password(request.password)
        
        # Create user via repository
        user = await self.user_repository.create(
            email=email,
            password_hash=hashed_password,
            role=UserRole.RECEIVER,
            is_active=True,
            is_verified=False,
        )
        
        return {
            "user_id": user.id,
            "email": user.email,
            "role": user.role.value,
        }
