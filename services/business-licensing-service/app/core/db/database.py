# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/core/db/database.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): os, typing, sqlalchemy, sqlalchemy.orm
# Imports (VI): os, typing, sqlalchemy, sqlalchemy.orm
# Functions (EN): _build_database_url_from_parts, get_db
# Functions (VI): _build_database_url_from_parts, get_db
# Classes (EN): none
# Classes (VI): none
# Variables (EN): raw_database_url, engine, SessionLocal, Base
# Variables (VI): raw_database_url, engine, SessionLocal, Base
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File: services/business-licensing-service/app/core/db/database.py
# INFRASTRUCTURE ONLY – NO BUSINESS LOGIC – NO SIDE EFFECTS

"""
Database Infrastructure Foundation
Nền tảng hạ tầng cơ sở dữ liệu

This module provides the foundational database infrastructure components:
- SQLAlchemy engine for database connections
- SessionLocal factory for creating database sessions
- Declarative Base for ORM model declarations (used in later phases)
- get_db() dependency for FastAPI route injection

Module này cung cấp các thành phần hạ tầng cơ sở dữ liệu nền tảng:
- SQLAlchemy engine để kết nối cơ sở dữ liệu
- SessionLocal factory để tạo database sessions
- Declarative Base cho khai báo ORM models (sử dụng ở giai đoạn sau)
- get_db() dependency để inject vào FastAPI routes

CRITICAL: This module contains NO business logic, NO ORM models,
NO repositories, NO services. It is pure infrastructure.

QUAN TRỌNG: Module này KHÔNG chứa logic nghiệp vụ, KHÔNG có ORM models,
KHÔNG có repositories, KHÔNG có services. Đây là hạ tầng thuần túy.
"""

import os
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, Session

# ============================================================================
# DATABASE CONFIGURATION
# CẤU HÌNH CƠ SỞ DỮ LIỆU
# ============================================================================

# Retrieve DATABASE_URL from environment variable
# Lấy DATABASE_URL từ biến môi trường
raw_database_url = os.getenv(
    "DATABASE_URL",
    "postgresql://<user>:<password>@<host>:5432/hccvn_ai"  # Default placeholder
)


def _build_database_url_from_parts() -> str:
    """
    Build DATABASE_URL from legacy POSTGRES_* env vars.
    Xây dựng DATABASE_URL từ các biến POSTGRES_* cũ.
    """
    user = os.getenv("POSTGRES_USER", "postgres")
    password = os.getenv("POSTGRES_PASSWORD", "postgres")
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5432")
    db = os.getenv("POSTGRES_DB", "hccvn_ai")
    return f"postgresql://{user}:{password}@{host}:{port}/{db}"


# Prefer explicit DATABASE_URL; fall back to POSTGRES_* when placeholder is present.
if "<" in raw_database_url and ">" in raw_database_url:
    DATABASE_URL = _build_database_url_from_parts()
else:
    DATABASE_URL = raw_database_url

# ============================================================================
# SQLALCHEMY ENGINE
# ============================================================================

# Create SQLAlchemy engine with safe defaults
# Tạo SQLAlchemy engine với các giá trị mặc định an toàn
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,  # Verify connections before using them
    echo=False,          # Set to True for SQL query logging (development only)
    future=True          # SQLAlchemy 2.x compatibility mode
)

# ============================================================================
# SESSION FACTORY
# NHÀ MÁY SESSION
# ============================================================================

# SessionLocal factory for creating database sessions
# SessionLocal factory để tạo database sessions
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    future=True  # SQLAlchemy 2.x compatibility mode
)

# ============================================================================
# DECLARATIVE BASE
# ============================================================================

# Declarative Base for ORM model declarations (used in STEP 5)
# Declarative Base cho khai báo ORM models (sử dụng ở BƯỚC 5)
Base = declarative_base()

# ============================================================================
# FASTAPI DEPENDENCY
# ============================================================================

def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency that provides a database session.
    FastAPI dependency cung cấp database session.

    Usage in FastAPI routes:
    Sử dụng trong FastAPI routes:

    @router.get("/items")
    def get_items(db: Session = Depends(get_db)):
        # Use db session here
        pass

    The session is automatically closed after the request completes.
    Session tự động đóng sau khi request hoàn thành.

    Yields:
        Session: SQLAlchemy database session

    Note: This is a generator that yields a session and ensures cleanup.
    Lưu ý: Đây là generator yield session và đảm bảo cleanup.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
