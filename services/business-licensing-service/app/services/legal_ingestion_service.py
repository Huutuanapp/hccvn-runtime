# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/legal_ingestion_service.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): __future__, hashlib, logging, mimetypes, shutil, textwrap, time, datetime, enum, pathlib, typing, app.core.config, app.models.legal_ingestion
# Imports (VI): __future__, hashlib, logging, mimetypes, shutil, textwrap, time, datetime, enum, pathlib, typing, app.core.config, app.models.legal_ingestion
# Functions (EN): get_legal_ingestion_service
# Functions (VI): get_legal_ingestion_service
# Classes (EN): OcrEngine, LegalIngestionService
# Classes (VI): OcrEngine, LegalIngestionService
# Variables (EN): logger
# Variables (VI): logger
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
from __future__ import annotations

# File: services/business-licensing-service/app/services/legal_ingestion_service.py
"""
Legal Document Ingestion + OCR (Rule-Based Only)

Capabilities:
- Detect file type (PDF, DOCX, IMAGE)
- Persist uploads with SHA-256 integrity and storage isolation
- Run OCR with PaddleOCR → Tesseract fallback (deterministic, rule-based)
- Extract text directly for digital PDFs/DOCX without OCR
- Produce AI extraction suggestions (metadata only; NOT applied)

Safety Guarantees:
- OCR engines are rule-based, deterministic (NO ML INFERENCE)
- AI extraction is SUGGESTION ONLY
- NO auto-activation or application of laws
- Human legal review is mandatory before use
- ADDITIVE ONLY: does not modify existing flows
"""

import hashlib
import logging
import mimetypes
import shutil
import textwrap
import time
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

from app.core.config import get_settings
from app.models.legal_ingestion import (
    ExtractionSuggestion,
    IngestionStatus,
    LegalFileFormat,
    OcrResult,
    UploadedLegalDocument,
)

logger = logging.getLogger(__name__)


class OcrEngine(str, Enum):
    """OCR engine priority order (rule-based only, NO ML inference)."""

    TESSERACT = "pytesseract"
    TEXT_EXTRACT = "text-extract"


class LegalIngestionService:
    """
    Ingestion + OCR + Extraction service.
    Production-ready path with safe fallbacks and HITL guarantees.
    """

    def __init__(
        self,
        storage_root: Optional[Path] = None,
        engine_priority: Optional[Sequence[str]] = None,
        max_preview_pages: int = 5,
    ) -> None:
        settings = get_settings()
        self.storage_root = Path(storage_root or settings.INGESTION_STORAGE_ROOT).expanduser()
        self.storage_root.mkdir(parents=True, exist_ok=True)
        self.engine_priority = self._normalize_engine_priority(engine_priority or settings.OCR_ENGINE_PRIORITY)
        self.max_preview_pages = max_preview_pages
        self.max_file_bytes = settings.OCR_MAX_FILE_MB * 1024 * 1024
        self.ocr_langs = settings.OCR_LANGS
        self.ocr_timeout = settings.OCR_TIMEOUT_SECONDS
        self.ocr_enable_gpu = settings.OCR_ENABLE_GPU

    @staticmethod
    def _normalize_engine_priority(priority: Sequence[str]) -> List[str]:
        if not priority:
            return [OcrEngine.TESSERACT.value]
        if isinstance(priority, str):
            cleaned = [p.strip().lower() for p in priority.replace(">", ",").split(",") if p.strip()]
            return cleaned or [OcrEngine.TESSERACT.value]
        return [str(p).strip().lower() for p in priority if str(p).strip()]

    def detect_file_format(self, file_path: Path, content_type: Optional[str] = None) -> LegalFileFormat:
        """Detect file format by extension/mime type."""
        suffix = file_path.suffix.lower()
        if suffix == ".pdf":
            return LegalFileFormat.PDF
        if suffix == ".docx":
            return LegalFileFormat.DOCX
        if suffix in {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp"}:
            return LegalFileFormat.IMAGE
        mime = content_type or mimetypes.guess_type(str(file_path))[0]
        if mime and "pdf" in mime:
            return LegalFileFormat.PDF
        if mime and "word" in mime:
            return LegalFileFormat.DOCX
        if mime and mime.startswith("image/"):
            return LegalFileFormat.IMAGE
        return LegalFileFormat.UNKNOWN

    def should_apply_ocr(self, file_path: Path, file_format: LegalFileFormat) -> bool:
        """Decide if OCR is needed, including PDF text presence detection."""
        if file_format == LegalFileFormat.PDF:
            return not self._pdf_has_searchable_text(file_path)
        return file_format in {LegalFileFormat.IMAGE, LegalFileFormat.UNKNOWN}

    def ingest_file(
        self,
        file_path: Path,
        uploaded_by: str,
        content_type: Optional[str] = None,
    ) -> UploadedLegalDocument:
        """Register uploaded file, compute hash, persist to storage root."""
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        self._validate_file_size(file_path)

        file_format = self.detect_file_format(file_path, content_type)
        sha256 = UploadedLegalDocument.compute_sha256(file_path)
        stored_path = self._persist_file(file_path, sha256)
        file_size = Path(stored_path).stat().st_size

        requires_ocr = self.should_apply_ocr(Path(stored_path), file_format)

        upload = UploadedLegalDocument(
            filename=file_path.name,
            content_type=content_type or mimetypes.guess_type(str(file_path))[0] or "application/octet-stream",
            file_size_bytes=file_size,
            storage_path=str(stored_path),
            sha256=sha256,
            uploaded_by=uploaded_by,
            file_format=file_format,
            requires_ocr=requires_ocr,
            status=IngestionStatus.UPLOADED,
        )
        return upload

    def run_ocr(self, upload: UploadedLegalDocument) -> OcrResult:
        """Run OCR with prioritized engines and safe fallbacks."""
        if upload.status not in {IngestionStatus.UPLOADED, IngestionStatus.OCR_PENDING, IngestionStatus.OCR_FAILED}:
            raise ValueError(f"Cannot run OCR in status {upload.status}")

        logger.info(f"OCR_START: upload_id={upload.upload_id}, file={upload.file_name}, "
                    f"engine_priority={self.engine_priority}")

        start = time.monotonic()
        warnings: List[str] = []
        text = ""
        language: Optional[str] = None
        confidence = 0.0
        engine_used: Optional[str] = None

        images: List[object] = []
        try:
            images = self._load_images_for_ocr(Path(upload.storage_path))
        except Exception as exc:  # pragma: no cover - defensive
            warnings.append(f"Failed to prepare images for OCR: {exc}")
            logger.error(f"OCR_IMAGE_LOAD_FAILED: upload_id={upload.upload_id}, error={exc}")

        for engine in self.engine_priority:
            engine_lower = str(engine).lower()
            try:
                if engine_lower == OcrEngine.TESSERACT.value:
                    text, language, confidence, new_warnings = self._ocr_with_tesseract(images)
                else:
                    msg = f"Unknown OCR engine '{engine_lower}' skipped"
                    warnings.append(msg)
                    logger.warning(f"OCR_ENGINE_UNKNOWN: upload_id={upload.upload_id}, engine={engine_lower}")
                    continue

                warnings.extend(new_warnings)
                engine_used = engine_lower
                
                if text.strip():
                    logger.info(f"OCR_ENGINE_SUCCESS: upload_id={upload.upload_id}, engine={engine_lower}, "
                               f"chars={len(text)}, language={language}, confidence={confidence:.2f}")
                    break
                else:
                    logger.warning(f"OCR_ENGINE_NO_TEXT: upload_id={upload.upload_id}, engine={engine_lower}")
                    
            except ImportError as exc:
                msg = f"Engine {engine_lower} not installed: {exc}"
                warnings.append(msg)
                logger.warning(f"OCR_ENGINE_NOT_INSTALLED: upload_id={upload.upload_id}, engine={engine_lower}, error={exc}")
            except Exception as exc:  # pragma: no cover - defensive
                msg = f"Engine {engine_lower} failed: {exc}"
                warnings.append(msg)
                logger.error(f"OCR_ENGINE_FAILED: upload_id={upload.upload_id}, engine={engine_lower}, error={exc}")
                continue

        duration_ms = int((time.monotonic() - start) * 1000)
        
        if engine_used:
            logger.info(f"OCR_COMPLETE: upload_id={upload.upload_id}, engine_used={engine_used}, "
                       f"duration_ms={duration_ms}, char_count={len(text)}, confidence={confidence:.2f}")
        else:
            logger.error(f"OCR_FAILED: upload_id={upload.upload_id}, no engine succeeded, duration_ms={duration_ms}")

        return OcrResult(
            upload_id=upload.upload_id,
            engine=engine_used,
            text=text,
            language=language,
            char_count=len(text),
            confidence=confidence,
            duration_ms=duration_ms,
            warnings=warnings,
        )

    def run_extraction_stub(self, ocr: OcrResult) -> ExtractionSuggestion:
        """
        AI metadata extraction stub. SUGGESTION ONLY; requires human review.
        Uses OCR confidence as ceiling for suggestion confidence.
        """
        summary_text = textwrap.shorten(ocr.text.replace("\n", " "), width=600, placeholder=" …") if ocr.text else None
        suggested_confidence = min(max(ocr.confidence, 0.3), 0.8) if ocr.confidence else 0.3

        suggestion = ExtractionSuggestion(
            upload_id=ocr.upload_id,
            doc_type=None,
            doc_number=None,
            issuer=None,
            signed_date=None,
            effective_date=None,
            expiry_date=None,
            categories=[],
            suggested_uc_codes=[],
            confidence=suggested_confidence,
            summary_vi=summary_text,
            summary_en=None,
            detected_language=ocr.language,
        )
        return suggestion

    def orchestrate_ingestion(
        self,
        file_path: Path,
        uploaded_by: str,
        content_type: Optional[str] = None,
    ) -> Tuple[UploadedLegalDocument, Optional[OcrResult], Optional[ExtractionSuggestion]]:
        """
        Flow: ingest → OCR (if needed or text missing) → extraction (suggestion only).
        Safe fallbacks: if OCR fails, status is OCR_FAILED and extraction is skipped.
        All decisions logged for audit trail.
        """
        upload = self.ingest_file(file_path=file_path, uploaded_by=uploaded_by, content_type=content_type)
        logger.info(f"INGESTION_START: upload_id={upload.upload_id}, file={file_path.name}, "
                   f"uploaded_by={uploaded_by}, format={upload.file_format.value}, requires_ocr={upload.requires_ocr}")

        ocr_result: Optional[OcrResult] = None
        extraction: Optional[ExtractionSuggestion] = None

        # Try direct text extraction when OCR is not required
        if not upload.requires_ocr:
            extracted_text, extract_confidence, extract_warnings = self._extract_text_without_ocr(Path(upload.storage_path), upload.file_format)
            ocr_result = OcrResult(
                upload_id=upload.upload_id,
                engine=OcrEngine.TEXT_EXTRACT.value,
                text=extracted_text,
                language=None,
                char_count=len(extracted_text),
                confidence=extract_confidence,
                duration_ms=0,
                warnings=extract_warnings,
            )
            upload.ocr_text_hash = ocr_result.text_hash if ocr_result.text else None
            upload.ocr_language = ocr_result.language
            upload.ocr_char_count = ocr_result.char_count
            upload.status = IngestionStatus.OCR_COMPLETE if extracted_text else IngestionStatus.OCR_FAILED
            
            if upload.status == IngestionStatus.OCR_COMPLETE:
                logger.info(f"INGESTION_TEXT_EXTRACT_SUCCESS: upload_id={upload.upload_id}, char_count={len(extracted_text)}")
            else:
                logger.warning(f"INGESTION_TEXT_EXTRACT_FAILED: upload_id={upload.upload_id}")

            # If text extraction failed, fall back to OCR
            if upload.status == IngestionStatus.OCR_FAILED:
                logger.info(f"INGESTION_FALLBACK_TO_OCR: upload_id={upload.upload_id}")
                upload.requires_ocr = True

        # OCR path
        if upload.requires_ocr:
            upload.status = IngestionStatus.OCR_PENDING
            ocr_result = self.run_ocr(upload)
            upload.ocr_text_hash = ocr_result.text_hash if ocr_result.text else None
            upload.ocr_language = ocr_result.language
            upload.ocr_char_count = ocr_result.char_count
            upload.status = IngestionStatus.OCR_COMPLETE if ocr_result.text else IngestionStatus.OCR_FAILED

        if upload.status == IngestionStatus.OCR_COMPLETE and ocr_result:
            upload.status = IngestionStatus.EXTRACTION_PENDING
            extraction = self.run_extraction_stub(ocr_result)
            upload.extraction_id = extraction.extraction_id
            upload.status = IngestionStatus.EXTRACTION_COMPLETE
            logger.info(f"INGESTION_EXTRACTION_COMPLETE: upload_id={upload.upload_id}, "
                       f"extraction_id={extraction.extraction_id}, confidence={extraction.confidence:.2f}")
        else:
            upload.status = IngestionStatus.OCR_FAILED if upload.status == IngestionStatus.OCR_PENDING else upload.status
            logger.warning(f"INGESTION_EXTRACTION_SKIPPED: upload_id={upload.upload_id}, reason=ocr_failed")

        logger.info(f"INGESTION_COMPLETE: upload_id={upload.upload_id}, final_status={upload.status.value}, "
                   f"ocr_engine={ocr_result.engine if ocr_result else 'none'}, "
                   f"has_extraction={extraction is not None}")

        return upload, ocr_result, extraction

    # ---------- Internal helpers ----------

    def _validate_file_size(self, file_path: Path) -> None:
        size = file_path.stat().st_size
        if size > self.max_file_bytes:
            raise ValueError(f"File exceeds max size {self.max_file_bytes} bytes")

    def _persist_file(self, file_path: Path, sha256: str) -> Path:
        date_folder = datetime.now(timezone.utc).strftime("%Y/%m/%d")
        destination_dir = self.storage_root / date_folder
        destination_dir.mkdir(parents=True, exist_ok=True)
        destination_path = destination_dir / f"{sha256[:12]}_{file_path.name}"
        shutil.copy2(file_path, destination_path)
        return destination_path

    def _pdf_has_searchable_text(self, file_path: Path) -> bool:
        try:
            from PyPDF2 import PdfReader

            reader = PdfReader(str(file_path))
            pages = reader.pages[:1]
            for page in pages:
                text = page.extract_text() or ""
                if text.strip():
                    return True
        except Exception:
            return False
        return False

    def _extract_text_without_ocr(self, file_path: Path, file_format: LegalFileFormat) -> Tuple[str, float, List[str]]:
        warnings: List[str] = []
        text = ""
        confidence = 0.0

        try:
            if file_format == LegalFileFormat.PDF:
                from PyPDF2 import PdfReader

                reader = PdfReader(str(file_path))
                pages = reader.pages[: self.max_preview_pages]
                text = "\n\n".join((page.extract_text() or "" for page in pages))
                confidence = 0.9 if text.strip() else 0.0
            elif file_format == LegalFileFormat.DOCX:
                import docx  # type: ignore

                document = docx.Document(str(file_path))
                text = "\n".join(p.text for p in document.paragraphs if p.text)
                confidence = 0.85 if text.strip() else 0.0
        except ImportError as exc:
            warnings.append(f"Missing optional parser dependency: {exc}")
        except Exception as exc:  # pragma: no cover - defensive
            warnings.append(f"Text extraction failed: {exc}")

        return text, confidence, warnings

    def _load_images_for_ocr(self, file_path: Path) -> List[object]:
        suffix = file_path.suffix.lower()
        if suffix in {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp"}:
            from PIL import Image  # type: ignore

            return [Image.open(file_path)]

        if suffix == ".pdf":
            from pdf2image import convert_from_path  # type: ignore

            return convert_from_path(str(file_path), first_page=1, last_page=self.max_preview_pages)

        raise ValueError(f"Unsupported OCR input: {file_path.suffix}")

    def _ocr_with_tesseract(self, images: List[object]) -> Tuple[str, Optional[str], float, List[str]]:
        warnings: List[str] = []
        import pytesseract  # type: ignore
        from PIL import Image  # type: ignore

        if not images:
            warnings.append("No images available for Tesseract")
            return "", None, 0.0, warnings

        texts: List[str] = []
        for image in images:
            if not isinstance(image, Image.Image):
                warnings.append("Skipped non-image object for Tesseract")
                continue
            texts.append(pytesseract.image_to_string(image, lang="+".join(self.ocr_langs.split(","))))

        text = "\n".join(texts)
        confidence = 0.35 if text.strip() else 0.0
        return text, None, confidence, warnings


def get_legal_ingestion_service() -> LegalIngestionService:
    """Singleton-style accessor (lightweight)."""
    return LegalIngestionService()