# ============================================
# File: hccvn-runtime/services/data-ingestion-service/app/api/v1/routers/ingestion.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): uuid, typing, datetime, fastapi, sqlalchemy.orm, app.core.deps, app.services.ingestion_service, app.services.adapters.rest_adapter, app.services.adapters.folder_adapter, app.services.adapters.email_adapter, app.models.ingestion_metadata, app.schemas.ingestion, app.core.config, logging
# Imports (VI): uuid, typing, datetime, fastapi, sqlalchemy.orm, app.core.deps, app.services.ingestion_service, app.services.adapters.rest_adapter, app.services.adapters.folder_adapter, app.services.adapters.email_adapter, app.models.ingestion_metadata, app.schemas.ingestion, app.core.config, logging
# Functions (EN): upload_file, batch_upload, start_folder_watch, get_stats, list_ingestions, health_check, readiness_check
# Functions (VI): upload_file, batch_upload, start_folder_watch, get_stats, list_ingestions, health_check, readiness_check
# Classes (EN): none
# Classes (VI): none
# Variables (EN): logger, router
# Variables (VI): logger, router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: app/api/v1/routers/ingestion.py
Purpose: FastAPI routers for ingestion endpoints
EN: REST API endpoints for file upload, folder watching, and statistics
VI: Các endpoint REST API để tải lên tệp và xem thống kê
"""

import uuid
from typing import Optional, List
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Query
from sqlalchemy.orm import Session

from app.core.deps import get_current_user_id, get_current_db
from app.services.ingestion_service import IngestionService
from app.services.adapters.rest_adapter import RestAdapter
from app.services.adapters.folder_adapter import FolderAdapter
from app.services.adapters.email_adapter import EmailAdapter
from app.models.ingestion_metadata import IngestionMetadata
from app.schemas.ingestion import (
    IngestionMetadataResponse, BatchUploadRequest, IngestionStatsResponse,
    SourceStatusResponse, HealthResponse
)
from app.core.config import settings
import logging


logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/api/v1/ingestion", tags=["ingestion"])


@router.post("/upload", response_model=IngestionMetadataResponse, status_code=201)
async def upload_file(
    file: UploadFile = File(...),
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_current_db),
):
    """
    EN: Upload single file via REST API (multipart)
    VI: Tải lên một tệp thông qua REST API
    
    - Supports PDF, DOCX, XLSX, TXT, CSV, JSON, XML, images
    - Max file size: 100 MB (configurable)
    - Returns ingestion metadata with checksum
    """
    # Check file size
    if file.size and file.size > settings.REST_API_MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large (max {settings.REST_API_MAX_FILE_SIZE / 1024 / 1024:.1f} MB)"
        )

    try:
        # Read file content
        content = await file.read()
        
        # Ingest via REST adapter
        rest_adapter = RestAdapter(user_id, settings.UPLOAD_DIR)
        
        # Create IngestionSource from upload
        from app.services.adapters.base_adapter import IngestionSource
        source = IngestionSource(
            source_type="rest_api",
            source_path=f"upload://{file.filename}",
            filename=file.filename or "unknown",
            content_type=file.content_type or "application/octet-stream",
            file_size=len(content),
        )

        # Ingest with deduplication
        service = IngestionService(db)
        metadata, status_str = await service.ingest_source(user_id, source, content)

        if status_str == "duplicate":
            logger.info(f"Duplicate upload detected: {file.filename}")
            return IngestionMetadataResponse.from_orm(metadata)

        return IngestionMetadataResponse.from_orm(metadata)

    except Exception as e:
        logger.error(f"Upload failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Upload failed: {str(e)}"
        )
    finally:
        await file.close()


@router.post("/batch-upload", response_model=IngestionStatsResponse, status_code=202)
async def batch_upload(
    files: List[UploadFile] = File(...),
    request: BatchUploadRequest = None,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_current_db),
):
    """
    EN: Upload multiple files at once
    VI: Tải lên nhiều tệp cùng lúc
    
    - Process up to 100 files per batch
    - Returns batch statistics
    - Supports deduplication across batch
    """
    if len(files) > 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Maximum 100 files per batch"
        )

    service = IngestionService(db)
    ingested = 0
    duplicates = 0
    errors = 0

    for file in files:
        try:
            content = await file.read()
            source = IngestionSource(
                source_type="rest_api",
                source_path=f"upload://{file.filename}",
                filename=file.filename or "unknown",
                content_type=file.content_type or "application/octet-stream",
                file_size=len(content),
            )

            from app.services.adapters.base_adapter import IngestionSource
            _, status_str = await service.ingest_source(user_id, source, content)
            
            if status_str == "duplicate":
                duplicates += 1
            else:
                ingested += 1

        except Exception as e:
            logger.error(f"File {file.filename} failed: {str(e)}")
            errors += 1
        finally:
            await file.close()

    logger.info(f"Batch upload: {ingested} new, {duplicates} duplicates, {errors} errors")
    
    return await service.get_ingestion_stats(user_id)


@router.get("/folder-watch/start", status_code=202)
async def start_folder_watch(
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_current_db),
):
    """
    EN: Start folder watching for new files
    VI: Bắt đầu giám sát thư mục cho các tệp mới
    
    - Non-blocking operation (returns immediately)
    - Watches configured folder recursively
    - Yields sources to ingestion queue
    """
    if not settings.FOLDER_WATCH_ENABLED:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Folder watch is not enabled"
        )

    try:
        service = IngestionService(db)
        adapter = FolderAdapter(
            user_id,
            settings.FOLDER_WATCH_PATH,
            recursive=settings.FOLDER_WATCH_RECURSIVE
        )

        ingested = 0
        duplicates = 0

        async for source in adapter.fetch_sources():
            try:
                # Read file for checksum
                with open(source.source_path, "rb") as f:
                    content = f.read()

                metadata, status_str = await service.ingest_source(user_id, source, content)
                
                if status_str == "new":
                    ingested += 1
                else:
                    duplicates += 1

            except Exception as e:
                logger.error(f"Folder watch error: {str(e)}")
                continue

        return {
            "status": "completed",
            "ingested": ingested,
            "duplicates": duplicates,
            "stats": await service.get_ingestion_stats(user_id)
        }

    except Exception as e:
        logger.error(f"Folder watch failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Folder watch failed: {str(e)}"
        )


@router.get("/stats", response_model=IngestionStatsResponse)
async def get_stats(
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_current_db),
):
    """
    EN: Get ingestion statistics for current user
    VI: Nhận thống kê nhập cho người dùng hiện tại
    
    Returns:
    - Total files ingested
    - Count by status
    - Count by source type
    - Total bytes processed
    """
    service = IngestionService(db)
    return await service.get_ingestion_stats(user_id)


@router.get("/list", response_model=List[IngestionMetadataResponse])
async def list_ingestions(
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_current_db),
    status: Optional[str] = Query(None, description="Filter by status"),
    source_type: Optional[str] = Query(None, description="Filter by source type"),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
):
    """
    EN: List user's ingestions with filtering
    VI: Liệt kê các nhập của người dùng
    """
    query = db.query(IngestionMetadata).filter(
        IngestionMetadata.user_id == uuid.UUID(user_id)
    )

    if status:
        query = query.filter(IngestionMetadata.status == status)
    if source_type:
        query = query.filter(IngestionMetadata.source_type == source_type)

    records = query.order_by(
        IngestionMetadata.created_at.desc()
    ).offset(offset).limit(limit).all()

    return [IngestionMetadataResponse.from_orm(r) for r in records]


@router.get("/health", response_model=HealthResponse)
async def health_check(db: Session = Depends(get_current_db)):
    """
    EN: Health check endpoint (no auth required)
    VI: Kiểm tra sức khỏe dịch vụ
    """
    try:
        # Test database connection
        db.execute("SELECT 1")
        db_status = "ok"
    except Exception:
        db_status = "error"

    # Count pending ingestions
    pending_count = db.query(IngestionMetadata).filter(
        IngestionMetadata.status == "pending"
    ).count()

    overall_status = "ok" if db_status == "ok" else "error"

    return HealthResponse(
        status=overall_status,
        database=db_status,
        ingestion_queue=pending_count,
        timestamp=datetime.utcnow()
    )


@router.get("/ready", status_code=200)
async def readiness_check(db: Session = Depends(get_current_db)):
    """
    EN: Kubernetes readiness probe (no auth required)
    VI: Kiểm tra sẵn sàng cho Kubernetes
    """
    try:
        db.execute("SELECT 1")
        return {"status": "ready"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Not ready: {str(e)}"
        )
