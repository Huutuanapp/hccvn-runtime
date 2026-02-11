# ============================================
# File: hccvn-runtime/services/auth-service/alembic/env.py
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
# Variables (EN): config
# Variables (VI): config
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
Alembic environment configuration
EN: Alembic migration environment setup for PostgreSQL
VI: Cấu hình môi trường Alembic cho PostgreSQL
"""

from logging.config import fileConfig
from sqlalchemy import engine_from_config
from sqlalchemy import pool
from alembic import context
from app.core.config import get_db_url
import os

# Import models after config is loaded
try:
    from app.models import Base
    target_metadata = Base.metadata
except ImportError:
    # Fallback for migrations without models
    target_metadata = None

config = context.config

# Set SQLAlchemy URL from environment
# EN: Migrations MUST run inside Docker container - no sqlite fallback
# VI: Di chuyển PHẢI chạy trong Docker container - không có dự phòng sqlite
# If get_db_url() raises error, it will propagate immediately (no catch)
config.set_main_option('sqlalchemy.url', get_db_url())

# Interpret the config file for Python logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)


def run_migrations_offline() -> None:
    """
    Run migrations in 'offline' mode.
    EN: Offline migration mode - suitable for CI/CD without live database
    VI: Chế độ di chuyển ngoại tuyến - phù hợp cho CI/CD mà không có cơ sở dữ liệu trực tiếp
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
    Run migrations in 'online' mode.
    EN: Online migration mode - requires active database connection
    VI: Chế độ di chuyển trực tuyến - yêu cầu kết nối cơ sở dữ liệu hoạt động
    """
    configuration = config.get_section(config.config_ini_section)
    configuration["sqlalchemy.url"] = get_db_url()

    connectable = engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()