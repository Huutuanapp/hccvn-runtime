# ============================================
# File: hccvn-runtime/services/data-ingestion-service/app/services/ingestion_service.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): asyncio, hashlib, uuid, datetime, typing, logging, sqlalchemy.orm, sqlalchemy, sqlalchemy.exc, app.models.ingestion_metadata, app.models.ingestion_audit, app.services.adapters.base_adapter, app.core.config, app.core.metrics, time
# Imports (VI): asyncio, hashlib, uuid, datetime, typing, logging, sqlalchemy.orm, sqlalchemy, sqlalchemy.exc, app.models.ingestion_metadata, app.models.ingestion_audit, app.services.adapters.base_adapter, app.core.config, app.core.metrics, time
# Functions (EN): none
# Functions (VI): none
# Classes (EN): IngestionService
# Classes (VI): IngestionService
# Variables (EN): logger
# Variables (VI): logger
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: app/services/ingestion_service.py
Purpose: Core ingestion service handling deduplication, async processing, and observability
EN: Orchestrates ingestion with idempotency, audit logging, and performance optimization
VI: Phối hợp nhập dữ liệu với tính idempotent, ghi nhật ký kiểm toán và tối ưu hóa
"""

import asyncio
import hashlib
import uuid
from datetime import datetime, timedelta
from typing import Optional
import logging

from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from sqlalchemy.exc import IntegrityError

from app.models.ingestion_metadata import IngestionMetadata
from app.models.ingestion_audit import IngestionAudit
from app.services.adapters.base_adapter import IngestionSource
from app.core.config import settings
from app.core.metrics import (
    IngestionMetricsContext, dedup_cache_hits_total, dedup_cache_misses_total,
    dedup_lookup_seconds, concurrent_uploads_active
)
import time

logger = logging.getLogger(__name__)


class IngestionService:
    """
    EN: Core ingestion service with deduplication and audit logging
    
    Responsibilities:
    - Check for duplicate content (idempotency via checksum)
    - Create metadata records for new ingestions
    - Log all events to append-only audit table
    - Track performance metrics
    - Support high-throughput processing (1k+ files/day)
    
    VI: Dịch vụ nhập dữ liệu cốt lõi với khử trùng lặp và ghi nhật ký kiểm toán
    """

    def __init__(self, db: Session):
        self.db = db
        self.batch_id = uuid.uuid4()

    async def check_duplicate(self, source_type: str, checksum: str) -> Optional[IngestionMetadata]:
        """
        EN: Check if content with this checksum was ingested recently
        VI: Kiểm tra xem nội dung có được nhập gần đây hay không
        
        Returns:
            IngestionMetadata if duplicate found within DEDUP_TIMEOUT_HOURS, else None
        """
        lookup_start = time.time()
        timeout = datetime.utcnow() - timedelta(hours=settings.DEDUP_TIMEOUT_HOURS)

        existing = self.db.query(IngestionMetadata).filter(
            and_(
                IngestionMetadata.source_type == source_type,
                IngestionMetadata.checksum == checksum,
                IngestionMetadata.created_at > timeout,
            )
        ).first()

        dedup_lookup_seconds.observe(time.time() - lookup_start)
        if existing:
            dedup_cache_hits_total.labels(window_hours=settings.DEDUP_TIMEOUT_HOURS).inc()
        else:
            dedup_cache_misses_total.inc()

        return existing

    async def ingest_source(
        self,
        user_id: str,
        source: IngestionSource,
        file_content: bytes,
    ) -> tuple[IngestionMetadata, str]:
        """
        EN: Ingest single source with idempotency checking
        
        Returns:
            (IngestionMetadata record, status) where status is 'new' or 'duplicate'
            
        VI: Nhập một nguồn duy nhất với kiểm tra tính idempotent
        """
        concurrent_uploads_active.inc()
        try:
            async with IngestionMetricsContext(source.source_type) as metrics_ctx:
                metrics_ctx.bytes = len(file_content)
                return await self._ingest_source_impl(user_id, source, file_content)
        finally:
            concurrent_uploads_active.dec()
    
    async def _ingest_source_impl(
        self,
        user_id: str,
        source: IngestionSource,
        file_content: bytes,
    ) -> tuple[IngestionMetadata, str]:
        """Implementation of ingest_source wrapped by metrics context"""
        # Calculate checksum with streaming to avoid loading entire file in memory
        # EN: Stream hash calculation in 8KB chunks (prevents OOM on large files)
        # VI: Tính hash theo luồng với chunks 8KB (tránh OOM với file lớn)
        loop = asyncio.get_event_loop()
        
        def stream_checksum(data: bytes) -> str:
            """Stream checksum calculation for memory efficiency at scale"""
            hasher = hashlib.sha256()
            chunk_size = 8192  # 8KB chunks
            for i in range(0, len(data), chunk_size):
                hasher.update(data[i:i + chunk_size])
            return hasher.hexdigest()
        
        checksum = await loop.run_in_executor(None, stream_checksum, file_content)

        # Check for duplicate
        existing = await self.check_duplicate(source.source_type, checksum)

        if existing:
            # Log duplicate event
            await self._log_event(
                user_id=user_id,
                event_type="duplicate",
                ingestion_id=existing.id,
                source_type=source.source_type,
                source_path=source.source_path,
                filename=source.filename,
                status="duplicate",
                message=f"Duplicate content (checksum={checksum[:16]}...)",
                bytes_processed=source.file_size,
            )
            return existing, "duplicate"

        # Create new ingestion record
        metadata = IngestionMetadata(
            source_type=source.source_type,
            source_path=source.source_path,
            user_id=uuid.UUID(user_id),
            checksum=checksum,
            original_filename=source.filename,
            content_type=source.content_type,
            file_size_bytes=source.file_size,
            extracted_text=source.extracted_text,
            detected_language=source.detected_language,
            confidence_score=source.confidence_score or 0.0,
            model_version=source.model_version or "1.0",
            extraction_metadata=source.metadata or {},
            ingestion_batch_id=self.batch_id,
            status="pending",
        )

        try:
            self.db.add(metadata)
            self.db.commit()
            logger.info(f"Created ingestion record: {metadata.id}")

        except IntegrityError as e:
            # Handle unique constraint violation (race condition)
            self.db.rollback()
            logger.warning(f"Race condition detected: {str(e)}")
            # Retry check for duplicate
            existing = await self.check_duplicate(source.source_type, checksum)
            if existing:
                await self._log_event(
                    user_id=user_id,
                    event_type="duplicate",
                    ingestion_id=existing.id,
                    source_type=source.source_type,
                    source_path=source.source_path,
                    filename=source.filename,
                    status="duplicate",
                    message="Duplicate (race condition detected)",
                )
                return existing, "duplicate"
            raise

        # Log ingestion start event
        await self._log_event(
            user_id=user_id,
            event_type="start",
            ingestion_id=metadata.id,
            source_type=source.source_type,
            source_path=source.source_path,
            filename=source.filename,
            status="success",
            bytes_processed=source.file_size,
        )

        return metadata, "new"

    async def update_metadata(
        self,
        ingestion_id: uuid.UUID,
        status: str,
        extracted_text: Optional[str] = None,
        detected_language: Optional[str] = None,
        confidence_score: Optional[float] = None,
    ):
        """
        EN: Update ingestion metadata after processing
        VI: Cập nhật siêu dữ liệu nhập sau khi xử lý
        """
        metadata = self.db.query(IngestionMetadata).filter(
            IngestionMetadata.id == ingestion_id
        ).first()

        if not metadata:
            logger.error(f"Ingestion record not found: {ingestion_id}")
            return

        metadata.status = status
        if extracted_text:
            metadata.extracted_text = extracted_text
        if detected_language:
            metadata.detected_language = detected_language
        if confidence_score is not None:
            metadata.confidence_score = confidence_score

        self.db.commit()
        logger.info(f"Updated ingestion {ingestion_id}: status={status}")

    async def _log_event(
        self,
        user_id: str,
        event_type: str,
        ingestion_id: uuid.UUID,
        source_type: str,
        source_path: str,
        filename: str,
        status: str,
        message: Optional[str] = None,
        bytes_processed: Optional[int] = None,
        duration_ms: Optional[int] = None,
        context: Optional[dict] = None,
    ):
        """
        EN: Log immutable audit event (append-only)
        VI: Ghi nhật ký sự kiện kiểm toán bất biến
        """
        audit_log = IngestionAudit(
            event_type=event_type,
            user_id=uuid.UUID(user_id),
            ingestion_id=ingestion_id,
            source_type=source_type,
            source_path=source_path,
            filename=filename,
            bytes_processed=bytes_processed,
            duration_ms=duration_ms,
            status=status,
            message=message,
            context=context or {},
        )

        try:
            self.db.add(audit_log)
            self.db.commit()
        except Exception as e:
            logger.error(f"Failed to log audit event: {str(e)}")
            self.db.rollback()

    async def get_ingestion_stats(self, user_id: str) -> dict:
        """
        EN: Get ingestion statistics for user
        VI: Nhận thống kê nhập cho người dùng
        """
        user_uuid = uuid.UUID(user_id)

        total = self.db.query(IngestionMetadata).filter(
            IngestionMetadata.user_id == user_uuid
        ).count()

        by_status = {}
        for status in ["pending", "indexed", "ready_for_ai", "failed"]:
            count = self.db.query(IngestionMetadata).filter(
                and_(
                    IngestionMetadata.user_id == user_uuid,
                    IngestionMetadata.status == status,
                )
            ).count()
            by_status[status] = count

        by_source = {}
        for source_type in ["folder", "email", "rest_api"]:
            count = self.db.query(IngestionMetadata).filter(
                and_(
                    IngestionMetadata.user_id == user_uuid,
                    IngestionMetadata.source_type == source_type,
                )
            ).count()
            if count > 0:
                by_source[source_type] = count

        # Total bytes ingested
        from sqlalchemy import func
        total_bytes = self.db.query(
            func.sum(IngestionMetadata.file_size_bytes)
        ).filter(
            IngestionMetadata.user_id == user_uuid
        ).scalar() or 0

        return {
            "total_ingested": total,
            "by_status": by_status,
            "by_source": by_source,
            "total_bytes": total_bytes,
            "batch_id": str(self.batch_id),
        }
