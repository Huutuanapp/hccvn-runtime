# ============================================
# File: hccvn-runtime/services/data-ingestion-service/app/core/database.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): logging, time, sqlalchemy, sqlalchemy.orm, sqlalchemy.pool, app.core.config, app.core.metrics
# Imports (VI): logging, time, sqlalchemy, sqlalchemy.orm, sqlalchemy.pool, app.core.config, app.core.metrics
# Functions (EN): update_pool_metrics, before_cursor_execute, after_cursor_execute, init_db, get_db
# Functions (VI): update_pool_metrics, before_cursor_execute, after_cursor_execute, init_db, get_db
# Classes (EN): none
# Classes (VI): none
# Variables (EN): logger, engine, SessionLocal, Base
# Variables (VI): logger, engine, SessionLocal, Base
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: app/core/database.py
Purpose: SQLAlchemy engine, session factory, and Base class for ORM models
EN: Manages database connection and session lifecycle for PostgreSQL
VI: Quản lý kết nối cơ sở dữ liệu và vòng đời phiên làm việc
"""

import logging
import time
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.pool import QueuePool

from app.core.config import settings
from app.core.metrics import (
    db_pool_active_connections, db_pool_overflow_connections,
    db_pool_queued_requests, db_query_seconds
)

logger = logging.getLogger(__name__)


# Create SQLAlchemy engine with connection pooling
# EN: Pool settings optimized for 100M records/day (1,157 avg RPS, 5K peak RPS)
# VI: Cấu hình pool tối ưu cho 100M bản ghi/ngày
engine = create_engine(
    settings.DATABASE_URL,
    poolclass=QueuePool,
    pool_size=settings.DB_POOL_SIZE,
    max_overflow=settings.DB_MAX_OVERFLOW,
    pool_timeout=settings.DB_POOL_TIMEOUT,
    pool_recycle=settings.DB_POOL_RECYCLE,
    pool_pre_ping=True,
    echo=settings.DEBUG,
)


# =============================================================================
# DATABASE POOL METRICS INSTRUMENTATION
# =============================================================================
def update_pool_metrics():
    """
    Update connection pool metrics from SQLAlchemy engine pool state
    
    EN: Reflects actual pool status: active connections, overflow, queued requests
    VI: Phản ánh trạng thái thực tế của pool: kết nối hoạt động, tràn, yêu cầu xếp hàng
    """
    try:
        pool = engine.pool
        
        # Get active connections (checked out from pool)
        try:
            active = pool.checkedout()
        except AttributeError:
            active = len(pool._checked_out()) if hasattr(pool, '_checked_out') else 0
        
        db_pool_active_connections.set(active)
        
        # Get overflow connections (beyond pool_size)
        try:
            overflow = pool.overflow()
        except AttributeError:
            overflow = max(0, pool.checkedout() - pool.size()) if hasattr(pool, 'checkedout') else 0
        
        db_pool_overflow_connections.set(overflow)
        
        # Get queued requests waiting for connection
        try:
            # QueuePool uses queue.Queue internally
            if hasattr(pool, 'queue'):
                queued = pool.queue.qsize()
            else:
                queued = 0
        except Exception:
            queued = 0
        
        db_pool_queued_requests.set(queued)
        
    except Exception as e:
        # Failure-safe: log but don't raise (metrics errors don't break app)
        logger.warning(f"Failed to update pool metrics: {e}")


# Register query timing event listeners
@event.listens_for(engine, "before_cursor_execute", propagate=True)
def before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    """Record query start time for latency measurement"""
    conn.info['query_start_time'] = time.time()


@event.listens_for(engine, "after_cursor_execute", propagate=True)
def after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    """Record query duration and update pool metrics"""
    try:
        start_time = conn.info.pop('query_start_time', None)
        if start_time:
            duration = time.time() - start_time
            
            # Determine operation type from SQL statement
            stmt_upper = statement.strip().upper()
            if stmt_upper.startswith('SELECT'):
                operation = 'select'
            elif stmt_upper.startswith('INSERT'):
                operation = 'insert'
            elif stmt_upper.startswith('UPDATE'):
                operation = 'update'
            elif stmt_upper.startswith('DELETE'):
                operation = 'delete'
            elif stmt_upper.startswith('COMMIT'):
                operation = 'commit'
            elif stmt_upper.startswith('ROLLBACK'):
                operation = 'rollback'
            else:
                operation = 'other'
            
            # Record query latency
            db_query_seconds.labels(operation=operation).observe(duration)
            
            # Update pool metrics after each query
            update_pool_metrics()
    except Exception as e:
        # Failure-safe: log but don't raise
        logger.debug(f"Failed to record query metrics: {e}")

# Create session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# Base class for all ORM models
Base = declarative_base()


async def init_db():
    """
    EN: Initialize database - create all tables from ORM models
    VI: Khởi tạo cơ sở dữ liệu - tạo tất cả các bảng từ mô hình ORM
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


def get_db():
    """
    EN: Dependency injection for database session with pool metrics updates
    VI: Dependency injection cho phiên làm việc cơ sở dữ liệu
    """
    # Update pool metrics before obtaining session
    update_pool_metrics()
    
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        # Update pool metrics after closing session
        update_pool_metrics()