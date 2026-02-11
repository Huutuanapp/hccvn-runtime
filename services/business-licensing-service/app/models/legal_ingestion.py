# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/models/legal_ingestion.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): __future__, dataclasses, datetime, enum, pathlib, typing, uuid, hashlib
# Imports (VI): __future__, dataclasses, datetime, enum, pathlib, typing, uuid, hashlib
# Functions (EN): none
# Functions (VI): none
# Classes (EN): LegalFileFormat, IngestionStatus, ExtractionConfidenceBand, UploadedLegalDocument, OcrResult, ExtractionSuggestion, LegalTeachingIngestionRecord
# Classes (VI): LegalFileFormat, IngestionStatus, ExtractionConfidenceBand, UploadedLegalDocument, OcrResult, ExtractionSuggestion, LegalTeachingIngestionRecord
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
from __future__ import annotations

# File: services/business-licensing-service/app/models/legal_ingestion.py
"""
Legal Document Ingestion & OCR Models
Quản trị tệp pháp lý và OCR (chỉ gợi ý, không tự áp dụng luật)

STRICT GUARANTEES:
- AI extraction is SUGGESTION ONLY
- NEVER auto-activate or auto-apply laws
- Human legal review is mandatory before use
- ADDITIVE ONLY (no existing flows touched)
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import List, Optional
from uuid import uuid4
import hashlib


class LegalFileFormat(str, Enum):
    """Supported uploaded file formats."""

    PDF = "PDF"
    DOCX = "DOCX"
    IMAGE = "IMAGE"  # png, jpg, jpeg, tiff, bmp
    UNKNOWN = "UNKNOWN"


class IngestionStatus(str, Enum):
    """Lifecycle of an uploaded legal document."""

    UPLOADED = "UPLOADED"
    OCR_PENDING = "OCR_PENDING"
    OCR_FAILED = "OCR_FAILED"
    OCR_COMPLETE = "OCR_COMPLETE"
    EXTRACTION_PENDING = "EXTRACTION_PENDING"
    EXTRACTION_FAILED = "EXTRACTION_FAILED"
    EXTRACTION_COMPLETE = "EXTRACTION_COMPLETE"
    REVIEW_PENDING = "REVIEW_PENDING"  # Waiting for human legal review
    APPROVED = "APPROVED"  # Approved teaching input (still informational)
    REJECTED = "REJECTED"  # Rejected during review


class ExtractionConfidenceBand(str, Enum):
    """Coarse confidence buckets for safety and review triage."""

    LOW = "LOW"  # <0.60
    MEDIUM = "MEDIUM"  # 0.60-0.80
    HIGH = "HIGH"  # >0.80


@dataclass(frozen=True)
class UploadedLegalDocument:
    """
    Metadata for uploaded legal document (immutable record).
    Stores hash of original file for integrity and traceability.
    """

    upload_id: str = field(default_factory=lambda: f"UPL-{uuid4().hex[:12].upper()}")
    filename: str = ""
    content_type: str = ""
    file_size_bytes: int = 0
    storage_path: str = ""  # where the original file is stored
    sha256: str = ""  # hash of original bytes
    uploaded_by: str = ""  # officer id/name
    uploaded_at: datetime = field(default_factory=datetime.utcnow)

    file_format: LegalFileFormat = LegalFileFormat.UNKNOWN
    requires_ocr: bool = False
    status: IngestionStatus = IngestionStatus.UPLOADED

    # Optional references
    ocr_text_hash: Optional[str] = None
    ocr_language: Optional[str] = None
    ocr_char_count: Optional[int] = None
    extraction_id: Optional[str] = None

    def __post_init__(self):
        if not self.filename:
            raise ValueError("filename is required")
        if not self.storage_path:
            raise ValueError("storage_path is required")
        if not self.sha256:
            raise ValueError("sha256 is required to ensure integrity")
        if self.file_size_bytes < 0:
            raise ValueError("file_size_bytes cannot be negative")

    @staticmethod
    def compute_sha256(path: Path) -> str:
        """Compute SHA-256 hash of a file."""
        hasher = hashlib.sha256()
        with path.open("rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                hasher.update(chunk)
        return hasher.hexdigest()


@dataclass
class OcrResult:
    """
    OCR result (suggestion only). Does not activate or apply any law.
    """

    upload_id: str
    ocr_id: str = field(default_factory=lambda: f"OCR-{uuid4().hex[:12].upper()}")
    engine: Optional[str] = None  # paddleocr, vietocr, pytesseract, or text-extract
    text: str = ""
    language: Optional[str] = None
    char_count: int = 0
    confidence: float = 0.0  # 0.0 - 1.0
    duration_ms: Optional[int] = None  # execution time in milliseconds
    warnings: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)

    def __post_init__(self):
        if self.confidence < 0 or self.confidence > 1:
            raise ValueError("OCR confidence must be between 0 and 1")
        if self.char_count < 0:
            raise ValueError("OCR char_count cannot be negative")
        if self.duration_ms is not None and self.duration_ms < 0:
            raise ValueError("OCR duration_ms cannot be negative")

    @property
    def text_hash(self) -> str:
        return hashlib.sha256(self.text.encode("utf-8")).hexdigest()


@dataclass
class ExtractionSuggestion:
    """
    AI-extracted metadata (SUGGESTION ONLY).
    MUST be reviewed by human legal officer before use.
    """

    extraction_id: str = field(default_factory=lambda: f"EXT-{uuid4().hex[:12].upper()}")
    upload_id: str = ""
    doc_type: Optional[str] = None  # e.g., "LAW", "DECREE", "CIRCULAR"
    doc_number: Optional[str] = None  # e.g., "91/2020/QH14"
    issuer: Optional[str] = None  # e.g., "Quốc hội", "Chính phủ"
    signed_date: Optional[str] = None
    effective_date: Optional[str] = None
    expiry_date: Optional[str] = None
    categories: List[str] = field(default_factory=list)  # e.g., ["Enterprise", "Electronic Transactions"]
    suggested_uc_codes: List[str] = field(default_factory=list)
    confidence: float = 0.0  # model self-reported confidence (advisory only)
    confidence_band: ExtractionConfidenceBand = ExtractionConfidenceBand.LOW

    summary_vi: Optional[str] = None
    summary_en: Optional[str] = None
    detected_language: Optional[str] = None

    created_at: datetime = field(default_factory=datetime.utcnow)
    created_by: str = "AI_SUGGESTION_ONLY"  # explicit marker

    def __post_init__(self):
        if self.confidence < 0 or self.confidence > 1:
            raise ValueError("Extraction confidence must be between 0 and 1")
        self._set_confidence_band()

    def _set_confidence_band(self) -> None:
        if self.confidence >= 0.8:
            self.confidence_band = ExtractionConfidenceBand.HIGH
        elif self.confidence >= 0.6:
            self.confidence_band = ExtractionConfidenceBand.MEDIUM
        else:
            self.confidence_band = ExtractionConfidenceBand.LOW


@dataclass
class LegalTeachingIngestionRecord:
    """
    Combined record linking upload, OCR, and extraction suggestion.
    All data is informational and requires human legal review.
    """

    upload: UploadedLegalDocument
    ocr: Optional[OcrResult] = None
    extraction: Optional[ExtractionSuggestion] = None
    status: IngestionStatus = IngestionStatus.UPLOADED
    last_updated_at: datetime = field(default_factory=datetime.utcnow)

    def mark_status(self, new_status: IngestionStatus) -> None:
        self.status = new_status
        self.last_updated_at = datetime.now(timezone.utc)

    @property
    def has_ocr_text(self) -> bool:
        return bool(self.ocr and self.ocr.text)

    @property
    def has_extraction(self) -> bool:
        return self.extraction is not None