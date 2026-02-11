# ============================================
# File: hccvn-runtime/services/auth-service/app/services/repositories/user_repository_interface.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): abc, typing
# Imports (VI): abc, typing
# Functions (EN): none
# Functions (VI): none
# Classes (EN): IUserRepository
# Classes (VI): IUserRepository
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md

INFRASTRUCTURE LAYER – Repository pattern (abstraction)
DDD: Defines contracts, concrete implementations in infrastructure/
"""
from abc import ABC, abstractmethod
from typing import Optional


class IUserRepository(ABC):
    """
    USER REPOSITORY INTERFACE
    
    Abstract contract for user persistence.
    Concrete implementation in infrastructure layer (SQLAlchemy, etc.)
    """
    
    @abstractmethod
    async def find_by_email(self, email: str) -> Optional[dict]:
        """Find user by email. Returns: {id, email, ...} or None"""
        pass
    
    @abstractmethod
    async def create(self, email: str, password_hash: str, role: str, is_active: bool, is_verified: bool) -> dict:
        """Create new user. Returns: {id, email, role, ...}"""
        pass
    
    @abstractmethod
    async def find_by_id(self, user_id: int) -> Optional[dict]:
        """Find user by ID."""
        pass
    
    @abstractmethod
    async def update(self, user_id: int, **kwargs) -> dict:
        """Update user fields."""
        pass
