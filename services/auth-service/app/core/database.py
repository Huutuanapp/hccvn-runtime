# ============================================
# File: hccvn-runtime/services/auth-service/app/core/database.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): sqlalchemy, sqlalchemy.orm, typing, logging, app.core.config
# Imports (VI): sqlalchemy, sqlalchemy.orm, typing, logging, app.core.config
# Functions (EN): get_db, init_db
# Functions (VI): get_db, init_db
# Classes (EN): none
# Classes (VI): none
# Variables (EN): logger, settings, engine, SessionLocal
# Variables (VI): logger, settings, engine, SessionLocal
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/auth-service/app/core/database.py

Purpose:
- Centralized database engine & session management for Auth-Service.

EN:
- PostgreSQL ONLY (SQLite forbidden).
- Synchronous SQLAlchemy engine (by design).
- Used for authentication & IAM data only.
- NO migration logic, NO async engine.

VI:
- Chỉ dùng PostgreSQL.
- Engine đồng bộ (cố ý).
- Phục vụ dữ liệu xác thực & phân quyền.
- KHÔNG migrate schema, KHÔNG async DB.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator
import logging

from app.core.config import get_settings

# ------------------------------------------------------
# LOGGER
# ------------------------------------------------------
logger = logging.getLogger("auth.database")

settings = get_settings()

# ------------------------------------------------------
# DATABASE URL VALIDATION (FAIL-FAST)
# ------------------------------------------------------
try:
    db_url = settings.DATABASE_URL
    logger.info(
        f"Database configured: "
        f"{settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}/{settings.POSTGRES_DB}"
    )
    logger.info("PostgreSQL-only mode enforced (SQLite NOT supported)")
except ValueError as exc:
    logger.error("DATABASE_URL validation failed", exc_info=True)
    raise RuntimeError(
        "DATABASE_URL is required for auth-service startup.\n"
        "Set POSTGRES_HOST, POSTGRES_DB, POSTGRES_USER environment variables."
    ) from exc


# ------------------------------------------------------
# SQLALCHEMY ENGINE (SYNC, POSTGRESQL ONLY)
# ------------------------------------------------------
engine = create_engine(
    db_url,
    echo=settings.DEBUG,       # SQL logging in debug mode
    pool_pre_ping=True,        # Detect dropped connections
    pool_size=5,               # Small pool (auth-service load is low)
    max_overflow=10,
)

"""
EN:
- Synchronous SQLAlchemy engine.
- Stable, predictable, production-safe.

VI:
- Engine SQLAlchemy đồng bộ.
- Ưu tiên an toàn & ổn định cho auth-service.

SECURITY FREEZE:
- Do NOT replace with async engine.
- Do NOT use SQLite.
"""


# ------------------------------------------------------
# SESSION FACTORY
# ------------------------------------------------------
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

"""
Usage:
    with SessionLocal() as db:
        ...
"""


# ------------------------------------------------------
# FASTAPI DEPENDENCY
# ------------------------------------------------------
def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency providing a database session.

    EN:
    - One session per request.
    - Caller is responsible for commit/rollback.

    VI:
    - Mỗi request một session.
    - Commit / rollback do service xử lý.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ------------------------------------------------------
# DATABASE BOOTSTRAP (NOT MIGRATION)
# ------------------------------------------------------
def init_db() -> None:
    """
    Initialize database tables.

    EN:
    - Creates tables from SQLAlchemy models.
    - Intended ONLY for bootstrap / first run.
    - NOT a replacement for Alembic migrations.

    VI:
    - Tạo bảng từ model SQLAlchemy.
    - Chỉ dùng cho bootstrap ban đầu.
    - KHÔNG dùng để evolve schema.
    """
    # Alembic is the single source of truth for schema.
    # Bootstrap table creation is disabled to prevent duplicate DDL during startup.
    return None