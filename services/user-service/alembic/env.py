# ============================================
# File: hccvn-runtime/services/user-service/alembic/env.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): logging.config, sqlalchemy, alembic, app.core.config, os
# Imports (VI): logging.config, sqlalchemy, alembic, app.core.config, os
# Functions (EN): run_migrations_offline, run_migrations_online
# Functions (VI): run_migrations_offline, run_migrations_online
# Classes (EN): none
# Classes (VI): none
# Variables (EN): config, settings
# Variables (VI): config, settings
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
Alembic environment configuration
EN: Alembic migration environment setup for PostgreSQL
VI: Cấu hình môi trường Alembic cho PostgreSQL

PURPOSE:
- Configure database connection for Alembic
- Auto-discover ORM models for schema generation
- Support offline and online migration modes
"""

from logging.config import fileConfig
from sqlalchemy import engine_from_config
from sqlalchemy import pool
from alembic import context
from app.core.config import get_settings
import os

# Import models after config is loaded
try:
    from app.core.database import Base
    target_metadata = Base.metadata
except ImportError:
    # EN: Fallback for migrations without models
    # VI: Dự phòng cho di chuyển mà không có mô hình
    target_metadata = None

config = context.config
settings = get_settings()

# EN: Set SQLAlchemy URL from environment
# VI: Đặt URL SQLAlchemy từ biến môi trường
# Migrations MUST run inside Docker container - no sqlite fallback
config.set_main_option('sqlalchemy.url', settings.get_database_url)

# EN: Interpret the config file for Python logging
# VI: Giải thích tệp cấu hình cho ghi nhật ký Python
if config.config_file_name is not None:
    fileConfig(config.config_file_name)


def run_migrations_offline() -> None:
    """
    EN: Run migrations in 'offline' mode.
    VI: Chạy di chuyển ở chế độ 'ngoại tuyến'.
    
    Offline migration mode - suitable for CI/CD without live database connection.
    Generates SQL scripts without executing them.
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """
    EN: Run migrations in 'online' mode.
    VI: Chạy di chuyển ở chế độ 'trực tuyến'.
    
    Online migration mode - connects to a live database and executes migrations.
    Used in production and development environments.
    """
    
    # EN: Create engine with environment settings
    # VI: Tạo engine với cấu hình môi trường
    configuration = config.get_section(config.config_ini_section)
    configuration["sqlalchemy.url"] = settings.get_database_url
    
    connectable = engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            compare_server_default=True,
        )

        with context.begin_transaction():
            context.run_migrations()


# EN: Determine migration mode based on Alembic context
# VI: Xác định chế độ di chuyển dựa trên bối cảnh Alembic
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()