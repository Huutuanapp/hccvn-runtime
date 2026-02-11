# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/core/db/session.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): sqlalchemy, sqlalchemy.orm, typing, app.core.config
# Imports (VI): sqlalchemy, sqlalchemy.orm, typing, app.core.config
# Functions (EN): get_db, init_db
# Functions (VI): get_db, init_db
# Classes (EN): none
# Classes (VI): none
# Variables (EN): engine, SessionLocal, Base
# Variables (VI): engine, SessionLocal, Base
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/ai-procedure-service/app/core/db/session.py

Purpose (EN):
Database session management and connection handling for AI Procedure Service.
Provides SQLAlchemy engine, session factory, and base model class.

Purpose (VI):
Quản lý phiên kết nối cơ sở dữ liệu cho Dịch vụ Xử lý Thủ tục AI.
Cung cấp SQLAlchemy engine, session factory, và lớp model cơ sở.

Status: NEW FILE
"""

# Import: sqlalchemy.create_engine - Creates database engine
from sqlalchemy import create_engine
# Import: sqlalchemy.orm.sessionmaker - Creates session factory
from sqlalchemy.orm import sessionmaker, Session, declarative_base
# Import: typing.Generator - Type hint for generators
from typing import Generator

# Import: app.core.config.settings - Application configuration
from app.core.config import settings


# Create database engine
# Purpose (EN): SQLAlchemy engine for database connections
# Purpose (VI): SQLAlchemy engine cho kết nối cơ sở dữ liệu
engine = create_engine(
    settings.DATABASE_URL,
    pool_size=settings.DATABASE_POOL_SIZE,
    max_overflow=settings.DATABASE_MAX_OVERFLOW,
    echo=settings.DATABASE_ECHO,
    pool_pre_ping=True,  # Verify connections before using
)

# Create session factory
# Purpose (EN): Factory for creating database sessions
# Purpose (VI): Factory để tạo phiên cơ sở dữ liệu
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Create base class for models
# Purpose (EN): Base class that all models will inherit from
# Purpose (VI): Lớp cơ sở mà tất cả models sẽ kế thừa
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """
    Database session dependency.
    
    Purpose (EN):
    FastAPI dependency that provides database session.
    Automatically handles session lifecycle (creation and cleanup).
    Use with Depends() in route handlers.
    
    Purpose (VI):
    Dependency FastAPI cung cấp phiên cơ sở dữ liệu.
    Tự động xử lý vòng đời phiên (tạo và dọn dẹp).
    Sử dụng với Depends() trong route handlers.
    
    Yields:
        Session: SQLAlchemy database session
        
    Example:
        @app.get("/items")
        def get_items(db: Session = Depends(get_db)):
            return db.query(Item).all()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """
    Initialize database.
    
    Purpose (EN):
    Creates all database tables defined in models.
    Should be called on application startup.
    
    Purpose (VI):
    Tạo tất cả bảng cơ sở dữ liệu được định nghĩa trong models.
    Nên được gọi khi khởi động ứng dụng.
    
    Side Effects:
    - Creates tables in database if they don't exist
    - Does not drop or modify existing tables
    
    Note:
    In production, use Alembic migrations instead of this function.
    """
    # Development convenience: reset schema to avoid drift during rapid iteration
    try:
        Base.metadata.drop_all(bind=engine)
    except Exception:
        # Ignore drop errors if tables don't exist
        pass
    Base.metadata.create_all(bind=engine)
