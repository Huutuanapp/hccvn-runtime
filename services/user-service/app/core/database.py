# ============================================
# File: hccvn-runtime/services/user-service/app/core/database.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): sqlalchemy, sqlalchemy.orm, sqlalchemy.pool, app.core.config
# Imports (VI): sqlalchemy, sqlalchemy.orm, sqlalchemy.pool, app.core.config
# Functions (EN): init_db, get_db
# Functions (VI): init_db, get_db
# Classes (EN): none
# Classes (VI): none
# Variables (EN): settings, engine, SessionLocal, Base
# Variables (VI): settings, engine, SessionLocal, Base
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/user-service/app/core/database.py
Purpose: Database connection and session management
EN: SQLAlchemy engine, session factory, and Base class for ORM models
VI: Engine SQLAlchemy, session factory và lớp cơ sở cho mô hình ORM

ARCHITECTURE:
- Shared PostgreSQL connection
- Async-safe session handling
- Declarative base for all models
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from sqlalchemy.pool import NullPool
from app.core.config import get_settings

settings = get_settings()

# ========== DATABASE ENGINE ==========
# EN: Create SQLAlchemy engine with PostgreSQL dialect
# VI: Tạo engine SQLAlchemy với dialect PostgreSQL
# Note: NullPool disables connection pooling for stateless services
engine = create_engine(
    settings.get_database_url,
    echo=settings.DEBUG,
    poolclass=NullPool,  # EN: Stateless - no connection pooling
    connect_args={
        "connect_timeout": 5,
        "application_name": "user-service",
    }
)

# ========== SESSION FACTORY ==========
# EN: Session factory for dependency injection
# VI: Nhà máy phiên cho tiêm phụ thuộc
SessionLocal = sessionmaker(
    bind=engine,
    class_=Session,
    expire_on_commit=False,
)

# ========== DECLARATIVE BASE ==========
# EN: Base class for all ORM models
# VI: Lớp cơ sở cho tất cả các mô hình ORM
Base = declarative_base()


def init_db():
    """
    EN: Initialize database - create all tables from ORM models
    VI: Khởi tạo cơ sở dữ liệu - tạo tất cả các bảng từ mô hình ORM
    
    Called during application startup (via alembic in production)
    """
    Base.metadata.create_all(bind=engine)


def get_db() -> Session:
    """
    EN: Dependency for getting database session
    VI: Phụ thuộc để lấy phiên cơ sở dữ liệu
    
    Yields:
        Session: Database session
        
    Usage:
        @app.get("/users/me")
        async def get_user(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()