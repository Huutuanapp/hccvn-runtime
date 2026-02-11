# ============================================
# File: hccvn-runtime/services/auth-service/app/models/__init__.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): app.core.middleware.security_guard, app.models.user, app.models.audit_log, app.models.rbac, app.models.sessions, app.models.case_document
# Imports (VI): app.core.middleware.security_guard, app.models.user, app.models.audit_log, app.models.rbac, app.models.sessions, app.models.case_document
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
Auth Service Models + Middleware exports
EN: Expose ORM Base and core models for Alembic/SQLAlchemy discovery.
VI: Xuất Base và các mô hình lõi để Alembic/SQLAlchemy tự nhận diện.
"""

from app.core.middleware.security_guard import SecurityFreezeGuard
from app.models.user import Base, User, UserRole
from app.models.audit_log import AuditLog, TokenBlacklist
from app.models.rbac import Role, Permission, RolePermission
from app.models.sessions import SessionToken, MfaToken, RateLimitCounter
from app.models.case_document import Case, Document

__all__ = [
	"SecurityFreezeGuard",
	"Base",
	"User",
	"UserRole",
	"AuditLog",
	"TokenBlacklist",
	"Role",
	"Permission",
	"RolePermission",
	"SessionToken",
	"MfaToken",
	"RateLimitCounter",
	"Case",
	"Document",
]
