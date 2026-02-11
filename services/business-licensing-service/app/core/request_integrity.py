# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/core/request_integrity.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): uuid, typing, datetime, sqlalchemy.orm, sqlalchemy, sqlalchemy.exc, app.core.audit_logger
# Imports (VI): uuid, typing, datetime, sqlalchemy.orm, sqlalchemy, sqlalchemy.exc, app.core.audit_logger
# Functions (EN): get_request_integrity_validator
# Functions (VI): get_request_integrity_validator
# Classes (EN): IdempotencyCache, RequestIntegrityValidator
# Classes (VI): IdempotencyCache, RequestIntegrityValidator
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File: services/business-licensing-service/app/core/request_integrity.py
# PHASE 12 – AUDIT LOGGING & TRANSACTION SAFETY
# REQUEST INTEGRITY & IDEMPOTENCY ENFORCEMENT

"""
Request Integrity Validator
Trình xác thực tính toàn vẹn của yêu cầu

Enforces request-level integrity guarantees:
- request_id uniqueness (idempotency)
- Prevents duplicate procedure creation
- Tracks all request_ids in audit log

Thực thi các bảo đảm toàn vẹn cấp yêu cầu:
- Tính duy nhất của request_id (idempotency)
- Ngăn chặn tạo thủ tục trùng lặp
- Theo dõi tất cả request_ids trong nhật ký kiểm toán
"""

from uuid import UUID
from typing import Optional, Dict, Set
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from sqlalchemy.exc import SQLAlchemyError

from app.core.audit_logger import audit_logger


# ============================================================================
# IDEMPOTENCY CACHE (IN-MEMORY)
# BỘ NHỚ CACHE IDEMPOTENCY
# ============================================================================

class IdempotencyCache:
    """
    In-memory cache for tracking recent request_ids.
    Bộ nhớ cache trong bộ nhớ để theo dõi request_ids gần đây.

    Provides fast lookup for idempotency enforcement without hitting DB.
    Cung cấp tra cứu nhanh để thực thi idempotency mà không cần đến DB.

    NOTE: In production, consider using Redis for distributed idempotency.
    LƯU Ý: Trong sản xuất, hãy cân nhắc sử dụng Redis để idempotency phân tán.
    """

    # Cache entry structure: {request_id: (procedure_id, timestamp)}
    _cache: Dict[UUID, tuple] = {}

    # Cache expiry: 24 hours (idempotency window)
    # Hết hạn cache: 24 giờ (cửa sổ idempotency)
    CACHE_EXPIRY = timedelta(hours=24)

    @classmethod
    def add(cls, request_id: UUID, procedure_id: UUID) -> None:
        """
        Add request_id to idempotency cache.
        Thêm request_id vào bộ nhớ cache idempotency.

        Args:
            request_id: Request ID to cache / ID yêu cầu để lưu vào bộ nhớ cache
            procedure_id: Associated procedure ID / ID thủ tục liên quan
        """
        now = datetime.now(timezone.utc)
        cls._cache[request_id] = (procedure_id, now)

    @classmethod
    def get(cls, request_id: UUID) -> Optional[UUID]:
        """
        Get cached procedure_id for request_id.
        Lấy procedure_id được lưu vào bộ nhớ cache cho request_id.

        Returns None if not found or expired.
        Trả về None nếu không tìm thấy hoặc hết hạn.

        Args:
            request_id: Request ID to look up / ID yêu cầu để tra cứu

        Returns:
            Cached procedure_id or None / Procedure_id được lưu hoặc None
        """
        if request_id not in cls._cache:
            return None

        procedure_id, timestamp = cls._cache[request_id]

        # Check if cache entry has expired
        # Kiểm tra xem mục nhập bộ nhớ cache đã hết hạn chưa
        now = datetime.now(timezone.utc)
        if now - timestamp > cls.CACHE_EXPIRY:
            del cls._cache[request_id]
            return None

        return procedure_id

    @classmethod
    def clear_expired(cls) -> None:
        """
        Remove expired entries from cache.
        Xóa các mục nhập hết hạn khỏi bộ nhớ cache.

        Called periodically to prevent unbounded memory growth.
        Được gọi định kỳ để ngăn chặn tăng bộ nhớ không bị ràng buộc.
        """
        now = datetime.now(timezone.utc)
        expired_ids = [
            rid for rid, (_, ts) in cls._cache.items()
            if now - ts > cls.CACHE_EXPIRY
        ]
        for rid in expired_ids:
            del cls._cache[rid]


# ============================================================================
# REQUEST INTEGRITY VALIDATOR
# TRÌNH XÁCTHỰC TÍNH TOÀN VẸN CỦA YÊU CẦU
# ============================================================================

class RequestIntegrityValidator:
    """
    Validates request integrity and enforces idempotency.
    Xác thực tính toàn vẹn của yêu cầu và thực thi idempotency.

    Responsibilities:
    - Check for duplicate request_ids (idempotency)
    - Reject duplicate create requests
    - Return cached result for duplicate requests
    - Log all idempotency checks

    Trách nhiệm:
    - Kiểm tra request_ids trùng lặp (idempotency)
    - Từ chối các yêu cầu tạo trùng lặp
    - Trả về kết quả được lưu để yêu cầu trùng lặp
    - Ghi âm tất cả các kiểm tra idempotency
    """

    def __init__(self, db: Session):
        """
        Initialize request integrity validator.
        Khởi tạo trình xác thực tính toàn vẹn yêu cầu.

        Args:
            db: Database session / Phiên cơ sở dữ liệu
        """
        self.db = db

    def validate_request_id_uniqueness(
        self,
        request_id: UUID,
        procedure_code: str
    ) -> Optional[UUID]:
        """
        Validate that request_id is unique (first request with this ID).
        Xác thực rằng request_id là duy nhất (yêu cầu đầu tiên có ID này).

        Returns cached procedure_id if this is a duplicate request.
        Trả về procedure_id được lưu nếu đây là yêu cầu trùng lặp.

        Implementation:
        1. Check in-memory cache first (fast path)
        2. Check database for previous requests
        3. Return cached procedure_id if duplicate found
        4. Return None if request_id is unique

        Triển khai:
        1. Kiểm tra bộ nhớ cache trong bộ nhớ trước (đường dẫn nhanh)
        2. Kiểm tra cơ sở dữ liệu để tìm các yêu cầu trước
        3. Trả về procedure_id được lưu nếu tìm thấy trùng lặp
        4. Trả về None nếu request_id là duy nhất

        Args:
            request_id: Request ID to validate / ID yêu cầu để xác thực
            procedure_code: Procedure type code / Mã loại thủ tục

        Returns:
            None if request_id is unique / None nếu request_id là duy nhất
            Cached procedure_id if duplicate found / Procedure_id được lưu nếu tìm thấy trùng lặp
        """
        # Fast path: check cache first
        # Đường dẫn nhanh: kiểm tra bộ nhớ cache trước
        cached_result = IdempotencyCache.get(request_id)
        if cached_result:
            return cached_result

        # Database lookup: check if request_id exists in ANY procedure type
        # Tra cứu cơ sở dữ liệu: kiểm tra xem request_id có tồn tại trong BẤT KỲ loại thủ tục nào
        try:
            from app.services.procedure_service import ProcedureService
            service = ProcedureService(self.db)

            # Try to get by request_id
            # Cố gắng lấy theo request_id
            existing = service.get_procedure_by_request_id(
                procedure_code=procedure_code,
                request_id=request_id
            )

            if existing:
                # Duplicate request found - cache the result
                # Tìm thấy yêu cầu trùng lặp - lưu kết quả vào bộ nhớ cache
                IdempotencyCache.add(request_id, existing.id)

                # Log the duplicate attempt
                # Ghi âm nỗ lực trùng lặp
                audit_logger.log_duplicate_request_rejected(
                    request_id=request_id,
                    procedure_code=procedure_code
                )

                return existing.id

            return None

        except Exception as e:
            # On error, treat as unique (fail-safe for availability)
            # Xử lý lỗi, coi như duy nhất (fail-safe cho tính khả dụng)
            # Log the error but don't fail the validation
            audit_logger.log_error_occurred(
                actor="SYSTEM",
                role="ADMIN",
                action="CREATE",
                error_message=f"Error validating request_id uniqueness: {str(e)}",
                procedure_code=procedure_code
            )
            return None

    def record_request_id(
        self,
        request_id: UUID,
        procedure_id: UUID
    ) -> None:
        """
        Record that a request_id was successfully processed.
        Ghi âm rằng request_id đã được xử lý thành công.

        Args:
            request_id: Request ID to record / ID yêu cầu để ghi âm
            procedure_id: Associated procedure ID / ID thủ tục liên quan
        """
        IdempotencyCache.add(request_id, procedure_id)


# ============================================================================
# SINGLETON INSTANCE
# INSTANCE SINGLETON
# ============================================================================

def get_request_integrity_validator(db: Session) -> RequestIntegrityValidator:
    """
    Factory for creating request integrity validator.
    Nhà máy để tạo trình xác thực tính toàn vẹn yêu cầu.

    Args:
        db: Database session / Phiên cơ sở dữ liệu

    Returns:
        Validator instance / Instance trình xác thực
    """
    return RequestIntegrityValidator(db)