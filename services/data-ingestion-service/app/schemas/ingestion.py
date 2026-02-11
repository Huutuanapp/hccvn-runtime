# ============================================
# File: hccvn-runtime/services/data-ingestion-service/app/schemas/ingestion.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, uuid, datetime, pydantic
# Imports (VI): typing, uuid, datetime, pydantic
# Functions (EN): none
# Functions (VI): none
# Classes (EN): IngestionMetadataResponse, BatchUploadRequest, IngestionStatsResponse, FolderWatchConfigRequest, EmailConfigRequest, SourceStatusResponse, HealthResponse
# Classes (VI): IngestionMetadataResponse, BatchUploadRequest, IngestionStatsResponse, FolderWatchConfigRequest, EmailConfigRequest, SourceStatusResponse, HealthResponse
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: app/schemas/ingestion.py
Purpose: Pydantic schemas for API requests and responses
EN: Request/response models for ingestion endpoints
VI: Mô hình yêu cầu/phản hồi cho các endpoint nhập
"""

from typing import Optional, List
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, Field


# Ingestion Metadata Response
class IngestionMetadataResponse(BaseModel):
    """EN: Ingestion metadata response model"""
    id: UUID = Field(..., description="Unique ingestion record ID")
    source_type: str = Field(..., description="Source type (folder|email|rest_api)")
    original_filename: str = Field(..., description="Original filename")
    content_type: str = Field(..., description="MIME type")
    file_size_bytes: int = Field(..., description="File size in bytes")
    detected_language: Optional[str] = Field(None, description="Detected language code")
    confidence_score: Optional[float] = Field(None, description="AI confidence (0.0-1.0)")
    status: str = Field(..., description="Status (pending|indexed|ready_for_ai|failed)")
    created_at: datetime = Field(..., description="Creation timestamp")
    extracted_text: Optional[str] = Field(None, description="Extracted text preview")

    class Config:
        from_attributes = True


# Batch Upload Request
class BatchUploadRequest(BaseModel):
    """EN: Batch upload metadata request"""
    source_type: str = Field("rest_api", description="Source type (fixed to rest_api)")
    user_note: Optional[str] = Field(None, description="User note for batch")


# Ingestion Statistics Response
class IngestionStatsResponse(BaseModel):
    """EN: Ingestion statistics response"""
    total_ingested: int = Field(..., description="Total files ingested")
    by_status: dict = Field(..., description="Count by status")
    by_source: dict = Field(..., description="Count by source type")
    total_bytes: int = Field(..., description="Total bytes ingested")
    batch_id: str = Field(..., description="Current batch ID")


# Folder Watch Configuration Request
class FolderWatchConfigRequest(BaseModel):
    """EN: Folder watch configuration"""
    folder_path: str = Field(..., description="Folder path to watch")
    recursive: bool = Field(True, description="Recursive scanning")
    file_extensions: Optional[List[str]] = Field(None, description="Supported extensions")


# Email Configuration Request
class EmailConfigRequest(BaseModel):
    """EN: Email IMAP configuration"""
    imap_host: str = Field(..., description="IMAP server hostname")
    imap_port: int = Field(993, description="IMAP server port")
    username: str = Field(..., description="Email username")
    password: str = Field(..., description="Email password")
    mailbox: str = Field("INBOX", description="Mailbox name")


# Source Status
class SourceStatusResponse(BaseModel):
    """EN: Active ingestion source status"""
    source_type: str = Field(..., description="Source type")
    enabled: bool = Field(..., description="Is source enabled")
    total_files: int = Field(0, description="Total files processed")
    total_bytes: int = Field(0, description="Total bytes processed")
    errors: int = Field(0, description="Number of errors")
    last_run: Optional[datetime] = Field(None, description="Last run timestamp")


# Health Check Response
class HealthResponse(BaseModel):
    """EN: Health check response"""
    status: str = Field(..., description="Health status (ok|degraded|error)")
    database: str = Field(..., description="Database connection status")
    ingestion_queue: int = Field(0, description="Pending ingestions")
    timestamp: datetime = Field(..., description="Response timestamp")