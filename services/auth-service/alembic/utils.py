# ============================================
# File: hccvn-runtime/services/auth-service/alembic/utils.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): sqlalchemy, sqlalchemy.orm, app.core.config, os
# Imports (VI): sqlalchemy, sqlalchemy.orm, app.core.config, os
# Functions (EN): get_db_url, check_migration_status, verify_migration
# Functions (VI): get_db_url, check_migration_status, verify_migration
# Classes (EN): none
# Classes (VI): none
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
Alembic database migration utilities

EN: Helper functions for running Alembic migrations
VI: Các hàm trợ giúp để chạy di chuyển Alembic
"""

from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker
from app.core.config import get_settings
import os


def get_db_url() -> str:
    """
    EN: Get database URL from configuration
    VI: Lấy URL cơ sở dữ liệu từ cấu hình
    """
    settings = get_settings()
    return settings.DATABASE_URL


def check_migration_status() -> dict:
    """
    EN: Check current migration status and applied revisions
    VI: Kiểm tra trạng thái di chuyển hiện tại và các bản sửa đổi được áp dụng
    
    Returns:
        dict with:
        - applied_revisions: List of revision IDs applied
        - pending_revisions: List of pending revision IDs
        - tables_exist: List of created tables
    """
    engine = create_engine(get_db_url())
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    
    return {
        'tables_exist': tables,
        'users_table_exists': 'users' in tables,
        'audit_logs_table_exists': 'audit_logs' in tables,
    }


def verify_migration() -> bool:
    """
    EN: Verify that migration was successful by checking table structure
    VI: Xác minh rằng di chuyển thành công bằng cách kiểm tra cấu trúc bảng
    
    Returns:
        True if tables exist with expected columns, False otherwise
    """
    engine = create_engine(get_db_url())
    inspector = inspect(engine)
    
    # Check if users table exists
    if 'users' not in inspector.get_table_names():
        return False
    
    # Check critical user columns
    user_columns = [col['name'] for col in inspector.get_columns('users')]
    required_user_cols = ['id', 'email', 'password_hash', 'role', 'is_active', 
                         'totp_secret', 'totp_enabled', 'reset_token']
    
    if not all(col in user_columns for col in required_user_cols):
        return False
    
    # Check if audit_logs table exists
    if 'audit_logs' not in inspector.get_table_names():
        return False
    
    # Check critical audit columns
    audit_columns = [col['name'] for col in inspector.get_columns('audit_logs')]
    required_audit_cols = ['id', 'actor_id', 'action', 'target', 'created_at']
    
    if not all(col in audit_columns for col in required_audit_cols):
        return False
    
    return True