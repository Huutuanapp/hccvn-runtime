# ============================================
# File: hccvn-runtime/services/user-service/app/models/user_profile.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): datetime, uuid, sqlalchemy, sqlalchemy.orm, app.core.database
# Imports (VI): datetime, uuid, sqlalchemy, sqlalchemy.orm, app.core.database
# Functions (EN): none
# Functions (VI): none
# Classes (EN): UserProfile
# Classes (VI): UserProfile
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/user-service/app/models/user_profile.py
Purpose: SQLAlchemy ORM model for user profiles
EN: User profile model with department, role, position, and AI learning consent
VI: Mô hình hồ sơ người dùng với bộ phận, vai trò, chức vị và sự đồng ý học tập AI

DESIGN:
- user_id (UUID) from auth-service JWT
- NO password or auth logic (auth-service only)
- Indexed for read-heavy queries
- Audit timestamps for compliance
"""

from datetime import datetime
from uuid import UUID
from sqlalchemy import Column, String, Boolean, DateTime, Index, Uuid
from sqlalchemy.orm import declarative_base
from app.core.database import Base


class UserProfile(Base):
    """
    EN: User profile model storing department, role, position, and AI consent.
    VI: Mô hình hồ sơ người dùng lưu trữ bộ phận, vai trò, chức vị và sự đồng ý AI.
    
    FIELDS:
    - user_id: UUID from auth-service JWT token
    - department: Government department name
    - role: Position role (ADMIN, REVIEWER, APPROVER, RECEIVER)
    - position: Job title
    - consent_ai_learning: Boolean flag for AI training participation
    - created_at: Profile creation timestamp (immutable)
    - updated_at: Last update timestamp
    
    INDICES:
    - user_id: Unique, frequently queried
    - created_at: For sorting/filtering by time
    - consent_ai_learning: For filtering AI participants
    """
    
    __tablename__ = "user_profiles"
    
    # EN: Primary key - User ID from auth-service (UUID)
    # VI: Khóa chính - ID người dùng từ auth-service (UUID)
    user_id = Column(
        Uuid(as_uuid=True),
        primary_key=True,
        nullable=False,
        doc="EN: Unique user ID from auth-service JWT; VI: ID người dùng duy nhất từ JWT auth-service"
    )
    
    # EN: Government department name
    # VI: Tên bộ phận chính phủ
    department = Column(
        String(255),
        nullable=True,
        doc="EN: Department name (e.g., 'Ministry of Finance'); VI: Tên bộ phận (ví dụ 'Bộ Tài chính')"
    )
    
    # EN: User role for RBAC (ADMIN, REVIEWER, APPROVER, RECEIVER)
    # VI: Vai trò người dùng cho RBAC (ADMIN, REVIEWER, APPROVER, RECEIVER)
    role = Column(
        String(50),
        nullable=True,
        default="RECEIVER",
        doc="EN: Role for authorization (ADMIN|REVIEWER|APPROVER|RECEIVER); VI: Vai trò cho ủy quyền"
    )
    
    # EN: Job position/title
    # VI: Chức vị/chức danh công việc
    position = Column(
        String(255),
        nullable=True,
        doc="EN: Job position or title; VI: Chức vị hoặc chức danh công việc"
    )
    
    # EN: Consent flag for AI learning and feedback
    # VI: Cờ sự đồng ý cho học tập AI và phản hồi
    consent_ai_learning = Column(
        Boolean,
        nullable=False,
        default=False,
        doc="EN: User consent for AI training with feedback data; VI: Sự đồng ý người dùng cho huấn luyện AI"
    )
    
    # EN: Profile creation timestamp (immutable)
    # VI: Thời điểm tạo hồ sơ (bất biến)
    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        doc="EN: Profile creation timestamp (immutable); VI: Thời điểm tạo hồ sơ (bất biến)"
    )
    
    # EN: Last update timestamp
    # VI: Thời điểm cập nhật lần cuối
    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        doc="EN: Last update timestamp; VI: Thời điểm cập nhật lần cuối"
    )
    
    # EN: Define table indexes for query performance
    # VI: Định nghĩa chỉ mục bảng để tối ưu hóa hiệu suất truy vấn
    __table_args__ = (
        Index('ix_user_profiles_user_id', 'user_id', unique=True),
        Index('ix_user_profiles_created_at', 'created_at'),
        Index('ix_user_profiles_consent_ai_learning', 'consent_ai_learning'),
    )
    
    def __repr__(self) -> str:
        """EN: String representation; VI: Biểu diễn chuỗi"""
        return f"<UserProfile(user_id={self.user_id}, role={self.role}, department={self.department})>"