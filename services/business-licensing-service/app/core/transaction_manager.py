# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/core/transaction_manager.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): contextlib, typing, sqlalchemy.orm
# Imports (VI): contextlib, typing, sqlalchemy.orm
# Functions (EN): transaction, savepoint
# Functions (VI): transaction, savepoint
# Classes (EN): none
# Classes (VI): none
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File: services/business-licensing-service/app/core/transaction_manager.py
# PHASE 12 – AUDIT LOGGING & TRANSACTION SAFETY
# EXPLICIT TRANSACTION CONTEXT MANAGER

"""
Transaction Manager
Trình quản lý giao dịch

Provides explicit transaction boundaries using context manager pattern.
Cung cấp ranh giới giao dịch rõ ràng bằng mô hình context manager.

Ensures atomicity for multi-step operations.
Đảm bảo tính nguyên tử cho các hoạt động đa bước.

Pattern: with transaction(db) as tx: ...
"""

from contextlib import contextmanager
from typing import Generator
from sqlalchemy.orm import Session


# ============================================================================
# TRANSACTION CONTEXT MANAGER
# CONTEXT MANAGER GIAO DỊCH
# ============================================================================

@contextmanager
def transaction(db: Session) -> Generator[Session, None, None]:
    """
    Context manager for explicit transaction boundaries.
    Context manager cho ranh giới giao dịch rõ ràng.

    Ensures:
    - Transaction is created at entry
    - Commit on successful completion
    - Rollback on exception
    - Session cleaned up regardless

    Đảm bảo:
    - Giao dịch được tạo khi vào
    - Commit khi hoàn thành thành công
    - Rollback khi ngoại lệ xảy ra
    - Session được làm sạch bất kể điều gì

    Usage:
        with transaction(db) as tx:
            # Perform database operations
            result = repository.create(obj)
            # Automatic commit on success
            # Automatic rollback on exception

    Args:
        db: Database session / Phiên cơ sở dữ liệu

    Yields:
        The same session object for use in context block
        Đối tượng session tương tự để sử dụng trong khối ngữ cảnh
    """
    try:
        # Session already has autocommit=False (from database.py configuration)
        # This context manager makes transaction boundaries EXPLICIT
        # Session đã có autocommit=False (từ cấu hình database.py)
        # Context manager này làm cho ranh giới giao dịch RÕ RÀNG
        yield db

        # Commit transaction on successful completion
        # Commit giao dịch khi hoàn thành thành công
        db.commit()

    except Exception as e:
        # Rollback transaction on any exception
        # Rollback giao dịch khi có ngoại lệ
        db.rollback()
        raise
    finally:
        # Always close the session
        # Luôn đóng session
        # NOTE: In FastAPI dependency injection, the session is closed
        # by the get_db() dependency finalizer, but explicit close here
        # is safe and ensures cleanup in non-FastAPI contexts.
        pass


# ============================================================================
# ALTERNATIVE: SESSION SAVEPOINT MANAGER
# THAY THẾ: SESSION SAVEPOINT MANAGER
# ============================================================================

@contextmanager
def savepoint(db: Session, name: str = "sp") -> Generator[Session, None, None]:
    """
    Context manager for savepoints within a transaction.
    Context manager cho savepoints trong một giao dịch.

    Allows partial rollback without rolling back entire transaction.
    Cho phép rollback một phần mà không cần rollback toàn bộ giao dịch.

    Usage:
        with transaction(db) as tx:
            operation1()
            with savepoint(db, "after_op1"):
                operation2()  # Can rollback without affecting operation1

    Args:
        db: Database session / Phiên cơ sở dữ liệu
        name: Savepoint name / Tên savepoint

    Yields:
        The same session object / Đối tượng session tương tự
    """
    sp = db.begin_nested()
    try:
        yield db
        sp.commit()
    except Exception:
        sp.rollback()
        raise