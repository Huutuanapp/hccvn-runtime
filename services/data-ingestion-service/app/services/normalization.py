# ============================================
# File: hccvn-runtime/services/data-ingestion-service/app/services/normalization.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): mimetypes, pathlib, typing, dataclasses, settings
# Imports (VI): mimetypes, pathlib, typing, dataclasses, settings
# Functions (EN): none
# Functions (VI): none
# Classes (EN): IngestionError, IngestedFileEntity, FileValidationService
# Classes (VI): IngestionError, IngestedFileEntity, FileValidationService
# Variables (EN): settings, file_validator
# Variables (VI): settings, file_validator
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md

DOMAIN LAYER – File ingestion domain model & rules
DDD: No DB access, no framework code, pure business logic
"""
import mimetypes
from pathlib import Path
from typing import Optional
from dataclasses import dataclass

from app.core.settings import get_settings


settings = get_settings()


class IngestionError(Exception):
    """Raised when ingestion validation fails."""


@dataclass
class IngestedFileEntity:
    """
    Domain entity: Ingested file (NO SQLAlchemy, NO DB refs)
    Pure domain model representing validated file for ingestion.
    """
    source_type: str
    filename: str
    checksum: str
    mime_type: str
    storage_path: str
    source_ref: Optional[str] = None
    owner_identifier: Optional[str] = None
    status: str = "ingested"


class FileValidationService:
    """
    DOMAIN SERVICE: File validation rules (framework-agnostic)
    Validates files against domain rules only.
    """
    
    def __init__(self, max_size_mb: int, blocked_exts: list, allowed_mimes: list):
        self.max_bytes = max_size_mb * 1024 * 1024
        self.blocked_extensions = blocked_exts
        self.allowed_mime_types = allowed_mimes
    
    def validate(self, content: bytes, filename: str, mime_type: Optional[str] = None) -> str:
        """
        Validate file against domain rules.
        Returns: resolved MIME type
        Raises: IngestionError if invalid
        """
        if len(content) > self.max_bytes:
            raise IngestionError(f"File too large. Max {self.max_bytes // (1024*1024)} MB")

        ext = Path(filename).suffix.lower()
        if ext in self.blocked_extensions:
            raise IngestionError(f"File extension '{ext}' is blocked")

        resolved_mime = mime_type or mimetypes.guess_type(filename)[0] or "application/octet-stream"
        if resolved_mime not in self.allowed_mime_types:
            raise IngestionError(f"MIME type '{resolved_mime}' is not allowed")

        return resolved_mime


# ✅ Create domain validator (framework config, but no DB)
file_validator = FileValidationService(
    max_size_mb=settings.MAX_FILE_SIZE_MB,
    blocked_exts=settings.BLOCKED_EXTENSIONS,
    allowed_mimes=settings.ALLOWED_MIME_TYPES,
)
