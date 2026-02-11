# ============================================
# File: hccvn-runtime/services/auth-service/app/services/repositories/sqlalchemy_user_repository.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, sqlalchemy.orm, app.models.user, user_repository_interface
# Imports (VI): typing, sqlalchemy.orm, app.models.user, user_repository_interface
# Functions (EN): none
# Functions (VI): none
# Classes (EN): SQLAlchemyUserRepository
# Classes (VI): SQLAlchemyUserRepository
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md

INFRASTRUCTURE LAYER – User repository implementation (SQLAlchemy)
DDD: Only DB access, transformation to/from ORM models, no business logic
"""
from typing import Optional
from sqlalchemy.orm import Session
from app.models.user import User, UserRole
from app.services.repositories.user_repository_interface import IUserRepository


class SQLAlchemyUserRepository(IUserRepository):
    """
    Concrete repository implementation using SQLAlchemy.
    
    ✅ Only handles DB queries & ORM mapping
    ✅ No business logic (delegated to domain/application)
    ✅ Returns plain dicts (not ORM models) to callers
    """
    
    def __init__(self, db_session: Session):
        self.db = db_session
    
    async def find_by_email(self, email: str) -> Optional[dict]:
        """Find user by email, return dict."""
        user = self.db.query(User).filter(User.email == email).first()
        return user.to_dict() if user else None
    
    async def create(self, email: str, password_hash: str, role: str, 
                    is_active: bool, is_verified: bool) -> dict:
        """Create user, persist, return dict."""
        user = User(
            email=email,
            password_hash=password_hash,
            role=UserRole[role.upper()] if isinstance(role, str) else role,
            is_active=is_active,
            is_verified=is_verified,
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user.to_dict()
    
    async def find_by_id(self, user_id: int) -> Optional[dict]:
        """Find user by ID."""
        user = self.db.query(User).filter(User.id == user_id).first()
        return user.to_dict() if user else None
    
    async def update(self, user_id: int, **kwargs) -> dict:
        """Update user fields."""
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise ValueError(f"User {user_id} not found")
        
        for key, value in kwargs.items():
            if hasattr(user, key):
                setattr(user, key, value)
        
        self.db.commit()
        self.db.refresh(user)
        return user.to_dict()
