# ============================================
# File: hccvn-runtime/services/auth-service/app/models/audit_log.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): datetime, sqlalchemy, sqlalchemy.orm, app.models.user
# Imports (VI): datetime, sqlalchemy, sqlalchemy.orm, app.models.user
# Functions (EN): none
# Functions (VI): none
# Classes (EN): AuditLog, TokenBlacklist
# Classes (VI): AuditLog, TokenBlacklist
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/auth-service/app/models/audit_log.py
Purpose: Audit trail for security-sensitive actions
EN: Immutable log of role changes, account locks, and admin actions
VI: Nhật ký bất biến về thay đổi vai trò, khóa tài khoản và hành động admin

COMPLIANCE:
- All role assignments must be auditable
- Track who made changes and why
- Immutable records (no updates/deletes)
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.models.user import Base


class AuditLog(Base):
    """
    Audit trail for security-sensitive actions.
    
    EN: Immutable log of user management actions
    VI: Nhật ký bất biến về hành động quản lý người dùng
    
    Logged Actions:
    - ROLE_CHANGE: Role assignment/update
    - ACCOUNT_LOCK: Account locked by admin
    - ACCOUNT_UNLOCK: Account unlocked by admin
    - USER_CREATE: New user created by admin
    - PASSWORD_RESET_ADMIN: Admin reset user password
    """
    
    __tablename__ = "audit_logs"
    
    # ========== PRIMARY KEY ==========
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # ========== ACTION INFO ==========
    action_type = Column(String(50), nullable=False, index=True)
    """
    EN: Type of action performed
    VI: Loại hành động được thực hiện
    
    Values:
    - ROLE_CHANGE
    - ACCOUNT_LOCK
    - ACCOUNT_UNLOCK
    - USER_CREATE
    - PASSWORD_RESET_ADMIN
    """
    
    target_user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    """
    EN: User who was affected by the action
    VI: Người dùng bị ảnh hưởng bởi hành động
    """
    
    performed_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    """
    EN: Admin who performed the action
    VI: Admin thực hiện hành động
    """
    
    # ========== CHANGE DETAILS ==========
    old_value = Column(String(255), nullable=True)
    """
    EN: Previous value (e.g., old role)
    VI: Giá trị trước đó (ví dụ: vai trò cũ)
    """
    
    new_value = Column(String(255), nullable=True)
    """
    EN: New value (e.g., new role)
    VI: Giá trị mới (ví dụ: vai trò mới)
    """
    
    reason = Column(Text, nullable=False)
    """
    EN: Reason for action (required for audit compliance)
    VI: Lý do hành động (bắt buộc để tuân thủ kiểm toán)
    """
    
    # ========== METADATA ==========
    ip_address = Column(String(45), nullable=True)
    """
    EN: IP address of admin who performed action
    VI: Địa chỉ IP của admin thực hiện hành động
    """
    
    user_agent = Column(String(255), nullable=True)
    """
    EN: Browser/client user agent
    VI: User agent của trình duyệt/client
    """
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    """
    EN: Timestamp of action (immutable)
    VI: Thời điểm hành động (bất biến)
    """
    
    # ========== RELATIONSHIPS ==========
    target_user = relationship("User", foreign_keys=[target_user_id], backref="audit_logs_as_target")
    performed_by_user = relationship("User", foreign_keys=[performed_by_user_id], backref="audit_logs_as_performer")
    
    def __repr__(self):
        return f"<AuditLog(id={self.id}, action={self.action_type}, target={self.target_user_id}, by={self.performed_by_user_id})>"
    
    def to_dict(self) -> dict:
        """Convert audit log to dictionary"""
        return {
            "id": self.id,
            "action_type": self.action_type,
            "target_user_id": self.target_user_id,
            "performed_by_user_id": self.performed_by_user_id,
            "old_value": self.old_value,
            "new_value": self.new_value,
            "reason": self.reason,
            "ip_address": self.ip_address,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class TokenBlacklist(Base):
    """
    Blacklist for revoked refresh tokens (logout).
    
    EN: Stores invalidated refresh tokens to prevent reuse
    VI: Lưu trữ refresh token đã vô hiệu hóa để ngăn tái sử dụng
    
    Use Case:
    - User logs out → refresh token added to blacklist
    - Token refresh checks blacklist before issuing new access token
    """
    
    __tablename__ = "token_blacklist"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    token = Column(String(500), unique=True, nullable=False, index=True)
    """
    EN: The refresh token that has been revoked
    VI: Refresh token đã bị thu hồi
    """
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    """
    EN: User who owned this token
    VI: Người dùng sở hữu token này
    """
    
    revoked_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    """
    EN: When token was blacklisted
    VI: Khi token bị đưa vào danh sách đen
    """
    
    expires_at = Column(DateTime, nullable=False)
    """
    EN: Original token expiry (for cleanup)
    VI: Thời điểm hết hạn gốc của token (để dọn dẹp)
    """
    
    def __repr__(self):
        return f"<TokenBlacklist(id={self.id}, user_id={self.user_id}, revoked_at={self.revoked_at})>"