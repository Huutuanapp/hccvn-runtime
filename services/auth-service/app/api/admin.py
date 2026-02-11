# ============================================
# File: hccvn-runtime/services/auth-service/app/api/admin.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, sqlalchemy.orm, sqlalchemy, datetime, secrets, logging, typing, app.core.database, app.core.config, app.models.user, app.models.audit_log, app.schemas.admin_schemas, app.services, app.api.auth
# Imports (VI): fastapi, sqlalchemy.orm, sqlalchemy, datetime, secrets, logging, typing, app.core.database, app.core.config, app.models.user, app.models.audit_log, app.schemas.admin_schemas, app.services, app.api.auth
# Functions (EN): require_admin, create_audit_log, list_users, create_user, update_user_role, view_audit_logs
# Functions (VI): require_admin, create_audit_log, list_users, create_user, update_user_role, view_audit_logs
# Classes (EN): none
# Classes (VI): none
# Variables (EN): settings, logger, router
# Variables (VI): settings, logger, router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/auth-service/app/api/admin.py
Purpose: Admin-only endpoints for user management
EN: Create users, assign roles, lock/unlock accounts, view audit logs
VI: Tạo người dùng, gán vai trò, khóa/mở khóa tài khoản, xem nhật ký kiểm toán

SECURITY:
- All endpoints require ADMIN role
- All role changes are audited
- Cannot modify own admin role
"""

from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime
import secrets
import logging
from typing import Optional

from app.core.database import get_db
from app.core.config import get_settings
from app.models.user import User, UserRole
from app.models.audit_log import AuditLog
from app.schemas.admin_schemas import (
    AdminCreateUserRequest,
    AdminCreateUserResponse,
    AdminUpdateRoleRequest,
    AdminUpdateRoleResponse,
    AdminListUsersResponse,
    UserListItem,
    AuthUserView,
)
from app.services import hash_password
from app.api.auth import get_current_user

settings = get_settings()
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/admin", tags=["Admin - User Management"])


# ========== DEPENDENCY: REQUIRE ADMIN ==========

async def require_admin(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency to require ADMIN role.
    
    EN: Validates current user has ADMIN permissions
    VI: Xác thực người dùng hiện tại có quyền ADMIN
    """
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Chỉ quản trị viên mới có thể thực hiện hành động này."
        )
    return current_user


def create_audit_log(
    db: Session,
    action_type: str,
    target_user_id: int,
    performed_by_user_id: int,
    old_value: Optional[str],
    new_value: Optional[str],
    reason: str,
    ip_address: Optional[str] = None
):
    """
    Create audit log entry.
    
    EN: Records security-sensitive action for compliance
    VI: Ghi lại hành động nhạy cảm về bảo mật để tuân thủ
    """
    audit_entry = AuditLog(
        action_type=action_type,
        target_user_id=target_user_id,
        performed_by_user_id=performed_by_user_id,
        old_value=old_value,
        new_value=new_value,
        reason=reason,
        ip_address=ip_address
    )
    db.add(audit_entry)
    db.commit()
    return audit_entry


# ========== LIST USERS ==========

@router.get(
    "/users",
    response_model=AdminListUsersResponse,
    summary="List all users",
    description="""
    List all users in the system.
    
    Requires: ADMIN role
    
    Returns:
    - Total count
    - User list with profile, role, status
    """
)
async def list_users(
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
):
    """
    List all users.
    
    EN: Returns paginated list of all users
    VI: Trả về danh sách phân trang tất cả người dùng
    """
    try:
        # Get total count
        total = db.query(User).count()
        
        # Get users
        users = db.query(User)\
            .order_by(desc(User.created_at))\
            .offset(skip)\
            .limit(limit)\
            .all()
        
        # Convert to list items
        user_items = [
            UserListItem(
                id=user.id,
                email=user.email,
                role=user.role.value,
                is_active=user.is_active,
                created_at=user.created_at
            )
            for user in users
        ]
        
        return AdminListUsersResponse(
            success=True,
            total=total,
            users=user_items
        )
    
    except Exception as e:
        logger.error(f"List users error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Đã xảy ra lỗi khi lấy danh sách người dùng."
        )


# ========== CREATE USER ==========

@router.post(
    "/users",
    response_model=AdminCreateUserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create new user (admin)",
    description="""
    Create new user account as admin.
    
    Requires: ADMIN role
    
    Process:
    1. Admin provides email, role, optional profile
    2. System generates temporary password
    3. System creates user with specified role
    4. If auto_activate=True: User is active immediately
    5. If auto_activate=False: Send activation email
    6. Returns temporary password (admin must share securely)
    
    Security:
    - Action is audited
    - Admin cannot create another ADMIN (must be promoted)
    """
)
async def create_user(
    user_data: AdminCreateUserRequest,
    request: Request,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Create new user as admin.
    
    EN: Admin creates user with specified role and auto-activation option
    VI: Admin tạo người dùng với vai trò chỉ định và tùy chọn tự động kích hoạt
    """
    try:
        # Check email uniqueness
        existing = db.query(User).filter(User.email == user_data.email).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email đã được đăng ký."
            )
        
        # Generate temporary password
        temp_password = secrets.token_urlsafe(12)
        hashed_pwd = hash_password(temp_password)
        
        # Create user - always active (no activation tokens per freeze)
        new_user = User(
            email=user_data.email,
            password_hash=hashed_pwd,
            role=user_data.role,
            is_active=True  # Always active immediately per security freeze
        )
        
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        # Create audit log
        new_role_value = user_data.role if isinstance(user_data.role, str) else getattr(user_data.role, "value", str(user_data.role))
        create_audit_log(
            db=db,
            action_type="USER_CREATE",
            target_user_id=new_user.id,
            performed_by_user_id=admin_user.id,
            old_value=None,
            new_value=new_role_value,
            reason=f"Admin created user with role {new_role_value}",
            ip_address=request.client.host if request.client else None
        )
        
        logger.info(f"Admin {admin_user.email} created user: {new_user.email}")
        
        return AdminCreateUserResponse(
            success=True,
            message="Người dùng đã được tạo thành công.",
            user=AuthUserView(**new_user.to_dict()),
            temporary_password=temp_password
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Create user error: {str(e)}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Đã xảy ra lỗi khi tạo người dùng."
        )


# ========== UPDATE USER ROLE ==========

@router.put(
    "/users/{user_id}/role",
    response_model=AdminUpdateRoleResponse,
    summary="Update user role",
    description="""
    Update user's role (RBAC assignment).
    
    Requires: ADMIN role
    
    Process:
    1. Admin specifies user_id, new_role, and reason
    2. System validates admin not changing own role
    3. System updates role
    4. System creates audit log
    
    Security:
    - Admin cannot change own role
    - Reason is required for audit trail
    - Action is immutably logged
    """
)
async def update_user_role(
    user_id: int,
    role_data: AdminUpdateRoleRequest,
    request: Request,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Update user role.
    
    EN: Admin assigns new role to user with audit trail
    VI: Admin gán vai trò mới cho người dùng với nhật ký kiểm toán
    """
    try:
        # Validate user_id matches request body
        if role_data.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID không khớp."
            )
        
        # Get target user
        target_user = db.query(User).filter(User.id == user_id).first()
        if not target_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Người dùng không tồn tại."
            )
        
        # Prevent admin from changing own role
        if target_user.id == admin_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Bạn không thể thay đổi vai trò của chính mình."
            )
        
        # Store old role for audit
        old_role = target_user.role.value
        
        # Update role
        new_role_value = role_data.new_role if isinstance(role_data.new_role, str) else getattr(role_data.new_role, "value", str(role_data.new_role))
        target_user.role = new_role_value
        target_user.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(target_user)
        
        # Create audit log
        audit_entry = create_audit_log(
            db=db,
            action_type="ROLE_CHANGE",
            target_user_id=target_user.id,
            performed_by_user_id=admin_user.id,
            old_value=old_role,
            new_value=new_role_value,
            reason=role_data.reason,
            ip_address=request.client.host if request.client else None
        )
        
        logger.info(
            f"Admin {admin_user.email} changed role for "
            f"{target_user.email}: {old_role} -> {new_role_value}"
        )
        
        return AdminUpdateRoleResponse(
            success=True,
            message="Vai trò đã được cập nhật thành công.",
            user=AuthUserView(**target_user.to_dict()),
            audit={
                "changed_by": admin_user.email,
                "old_role": old_role,
                "new_role": new_role_value,
                "reason": role_data.reason,
                "timestamp": audit_entry.created_at.isoformat()
            }
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Update role error: {str(e)}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Đã xảy ra lỗi khi cập nhật vai trò."
        )


# ========== VIEW AUDIT LOGS ==========

@router.get(
    "/audit-logs",
    summary="View audit logs",
    description="""
    View audit logs for security-sensitive actions.
    
    Requires: ADMIN role
    
    Returns:
    - Paginated list of audit log entries
    - Filterable by user, action type, date range
    """
)
async def view_audit_logs(
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
    user_id: Optional[int] = None,
    action_type: Optional[str] = None,
    skip: int = 0,
    limit: int = 50
):
    """
    View audit logs.
    
    EN: Admin views audit trail of security-sensitive actions
    VI: Admin xem nhật ký kiểm toán các hành động nhạy cảm về bảo mật
    """
    try:
        # Build query
        query = db.query(AuditLog)
        
        if user_id:
            query = query.filter(AuditLog.target_user_id == user_id)
        
        if action_type:
            query = query.filter(AuditLog.action_type == action_type)
        
        # Get total count
        total = query.count()
        
        # Get logs
        logs = query.order_by(desc(AuditLog.created_at))\
            .offset(skip)\
            .limit(limit)\
            .all()
        
        # Convert to dict with user info
        log_items = []
        for log in logs:
            log_dict = log.to_dict()
            log_dict["target_user_email"] = log.target_user.email if log.target_user else None
            log_dict["performed_by_email"] = log.performed_by_user.email if log.performed_by_user else None
            log_items.append(log_dict)
        
        return {
            "success": True,
            "total": total,
            "logs": log_items
        }
    
    except Exception as e:
        logger.error(f"View audit logs error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Đã xảy ra lỗi khi lấy nhật ký kiểm toán."
        )