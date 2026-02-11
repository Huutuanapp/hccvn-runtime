# ============================================
# File: hccvn-runtime/services/audit-service/alembic/env.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): logging.config, sqlalchemy, alembic, app.core.config, app.core.database, app.models.audit_model
# Imports (VI): logging.config, sqlalchemy, alembic, app.core.config, app.core.database, app.models.audit_model
# Functions (EN): run_migrations_offline, run_migrations_online
# Functions (VI): run_migrations_offline, run_migrations_online
# Classes (EN): none
# Classes (VI): none
# Variables (EN): config, target_metadata
# Variables (VI): config, target_metadata
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
Alembic environment configuration for audit-service.

EN:
This file connects Alembic with SQLAlchemy models
and environment-based configuration.

VI:
File cấu hình Alembic, kết nối migration với model
và cấu hình môi trường.
"""

from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool
from alembic import context

from app.core.config import settings
from app.core.database import Base
from app.models.audit_model import AuditRecord  # noqa: F401

config = context.config
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)

fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline():
    context.configure(
        url=settings.DATABASE_URL,
        target_metadata=target_metadata,
        literal_binds=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    connectable = engine_from_config(
        {"sqlalchemy.url": settings.DATABASE_URL},
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()