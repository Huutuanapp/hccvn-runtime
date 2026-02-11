# ============================================
# File: hccvn-runtime/services/data-ingestion-service/alembic/env.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): sys, os, logging.config, sqlalchemy, alembic, app.core.db, app.models, app.core.settings
# Imports (VI): sys, os, logging.config, sqlalchemy, alembic, app.core.db, app.models, app.core.settings
# Functions (EN): run_migrations_offline, run_migrations_online
# Functions (VI): run_migrations_offline, run_migrations_online
# Classes (EN): none
# Classes (VI): none
# Variables (EN): config, settings, target_metadata
# Variables (VI): config, settings, target_metadata
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
import sys
import os
from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool
from alembic import context

# add app path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app.core.db import Base
from app.models import *  # noqa
from app.core.settings import get_settings

config = context.config
settings = get_settings()
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata

def run_migrations_offline():
    url = config.get_main_option("sqlalchemy.url")
    context.configure(url=url, target_metadata=target_metadata, literal_binds=True, dialect_opts={"paramstyle": "named"})
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
