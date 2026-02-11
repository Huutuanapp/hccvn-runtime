# ============================================
# File: hccvn-runtime/services/auth-service/app/models/user.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): datetime, enum, sqlalchemy, sqlalchemy.orm, typing
# Imports (VI): datetime, enum, sqlalchemy, sqlalchemy.orm, typing
# Functions (EN): none
# Functions (VI): none
# Classes (EN): UserRole, User
# Classes (VI): UserRole, User
# Variables (EN): Base
# Variables (VI): Base
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/auth-service/app/models/user.py
Purpose: SQLAlchemy User model with RBAC support
EN: User database model with role-based access control for government platform
VI: Mô hình cơ sở dữ liệu người dùng với kiểm soát truy cập dựa trên vai trò

SECURITY DESIGN:
- Passwords stored as bcrypt hashes (NEVER plaintext)
- Email verification required
- Role-based permissions (RECEIVER → REVIEWER → APPROVER → ADMIN)
- 2FA/TOTP for ADMIN roles
- Audit trail with created_at
"""

from datetime import datetime
from enum import Enum as PyEnum
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum, Index
from sqlalchemy.orm import declarative_base
from typing import Optional

Base = declarative_base()


class UserRole(str, PyEnum):
    """
    User roles with hierarchical permissions.
    
    EN: Government internal roles for administrative procedure processing
    VI: Vai trò nội bộ chính phủ cho xử lý thủ tục hành chính
    
    Hierarchy (lowest to highest):
    1. RECEIVER: Can receive and submit applications
    2. REVIEWER: Can review and request changes
    3. APPROVER: Can approve or reject applications
    4. ADMIN: Full system access including user management
    """
    RECEIVER = "RECEIVER"      # Nhân viên tiếp nhận
    REVIEWER = "REVIEWER"      # Nhân viên thẩm định
    APPROVER = "APPROVER"      # Lãnh đạo phê duyệt
    ADMIN = "ADMIN"            # Quản trị viên hệ thống


class User(Base):
    """
    User account model with authentication and authorization.
    
    EN: Stores user credentials, activation status, and role permissions
    VI: Lưu trữ thông tin xác thực người dùng, trạng thái kích hoạt và quyền vai trò
    
    Security Features:
    - Password hashed with bcrypt (12 rounds)
    - Email activation required (is_active=False until confirmed)
    - Unique activation tokens (expires after 24 hours)
    - Failed login tracking
    - Last login timestamp
    
    RBAC Model:
    - Each user has ONE role (RECEIVER, REVIEWER, APPROVER, ADMIN)
    - Roles determine accessible API endpoints and UI features
    - Admin can manage all users and system settings
    """
    
    __tablename__ = "users"
    
    # ========== PRIMARY KEY ==========
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    """
    EN: Auto-incrementing primary key
    VI: Khóa chính tự động tăng
    """
    
    # ========== AUTHENTICATION ==========
    email = Column(String(255), unique=True, index=True, nullable=False)
    """
    EN: User's email address (unique identifier for login)
    VI: Địa chỉ email người dùng (định danh duy nhất để đăng nhập)
    
    Constraints:
    - UNIQUE: Only one account per email
    - INDEXED: Fast login lookups
    - REQUIRED: Cannot be null
    
    Format: valid@email.com (validated by Pydantic schema)
    """
    
    password_hash = Column(String(255), nullable=False)
    """
    EN: Bcrypt hashed password (NEVER store plaintext)
    VI: Mật khẩu băm bcrypt (KHÔNG BAO GIỜ lưu văn bản thuần)
    
    Format: $2b$12$... (bcrypt hash with 12 rounds)
    Length: ~60 characters
    
    Security:
    - Generated: passlib.hash.bcrypt.hash(plain_password)
    - Verified: passlib.hash.bcrypt.verify(plain_password, hash)
    """
    
    # ========== ACCOUNT STATUS ==========
    is_active = Column(Boolean, default=False, nullable=False)
    """
    EN: Account activation status (False until email confirmed)
    VI: Trạng thái kích hoạt tài khoản (False cho đến khi xác nhận email)
    
    Workflow:
    1. User registers → is_active=False
    2. System sends activation email with token
    3. User clicks link → is_active=True
    4. User can now login
    """


    # ========== EMAIL VERIFICATION ==========
    is_verified = Column(Boolean, default=False, nullable=False)
    """
    EN: Email verification status (False until email confirmed)
    VI: Trạng thái xác minh email (False cho đến khi xác nhận email)
    
    Workflow:
    1. User registers → is_verified=False
    2. System sends verification email
    3. User confirms → is_verified=True
    """
    
    # ========== PASSWORD RESET ==========
    reset_token = Column(String(255), unique=True, nullable=True, index=True)
    """
    EN: Unique token for password reset link (expires after 1 hour)
    VI: Token duy nhất cho liên kết đặt lại mật khẩu (hết hạn sau 1 giờ)
    
    Generated: secrets.token_urlsafe(32)
    Format: Reset link: {FRONTEND_URL}/reset-password?token={reset_token}
    """
    
    reset_token_expires = Column(DateTime, nullable=True)
    """
    EN: Reset token expiry timestamp (1 hour from creation)
    VI: Thời điểm hết hạn token đặt lại (1 giờ từ khi tạo)
    """
    
    # ========== ROLE-BASED ACCESS CONTROL ==========
    role = Column(Enum(UserRole), default=UserRole.RECEIVER, nullable=False, index=True)
    """
    EN: User's role for permission control
    VI: Vai trò người dùng để kiểm soát quyền hạn
    
    Roles:
    - RECEIVER: Submit applications
    - REVIEWER: Review and request changes
    - APPROVER: Approve or reject
    - ADMIN: Full system access
    
    Default: RECEIVER (lowest privilege)
    """
    
    # ========== 2FA / TOTP (ADMIN ROLE ONLY) ==========
    totp_secret = Column(String(255), nullable=True)
    """
    EN: Base32-encoded TOTP secret for 2FA (ADMIN role only)
    VI: Mã bí mật TOTP mã hóa Base32 cho 2FA (chỉ vai trò ADMIN)
    
    Security: Only for ADMIN users
    """
    
    totp_enabled = Column(Boolean, default=False, nullable=False)
    """
    EN: Whether 2FA/TOTP is enabled for this user
    VI: 2FA/TOTP có được bật cho người dùng này không
    """
    
    totp_backup_codes = Column(String(1000), nullable=True)
    """
    EN: Comma-separated backup codes for 2FA recovery
    VI: Mã sao lưu được phân tách bằng dấu phẩy để khôi phục 2FA
    """
    
    # ========== AUDIT TRAIL ==========
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    """
    EN: Account creation timestamp
    VI: Thời điểm tạo tài khoản
    """

    
    # ========== INDEXES ==========
    __table_args__ = (
        Index('ix_users_email_active', 'email', 'is_active'),
        Index('ix_users_role', 'role'),
    )
    """
    EN: Composite indexes for fast queries
    VI: Chỉ mục kết hợp cho truy vấn nhanh
    
    Indexes:
    - (email, is_active): Login lookup
    - (role): Permission filtering
    """
    
    def __repr__(self):
        return f"<User(id={self.id}, email={self.email}, role={self.role.value}, active={self.is_active})>"
    
    def to_dict(self) -> dict:
        """
        Convert user to dictionary (safe for JSON serialization).
        
        EN: Excludes sensitive fields (password_hash, totp_secret)
        VI: Loại trừ trường nhạy cảm (password_hash, totp_secret)
        """
        return {
            "id": self.id,
            "email": self.email,
            "role": self.role.value,
            "is_active": self.is_active,
            "is_verified": self.is_verified,
            "totp_enabled": self.totp_enabled,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }