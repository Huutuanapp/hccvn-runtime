# ============================================
# File: hccvn-runtime/services/data-ingestion-service/app/services/ai/pipeline.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): json, pathlib, typing, sqlalchemy.orm, app.services.audit, app.models, ocr_adapter, nlp_processor, classifier
# Imports (VI): json, pathlib, typing, sqlalchemy.orm, app.services.audit, app.models, ocr_adapter, nlp_processor, classifier
# Functions (EN): _load_text_from_file, process_record
# Functions (VI): _load_text_from_file, process_record
# Classes (EN): none
# Classes (VI): none
# Variables (EN): AI_VERSION
# Variables (VI): AI_VERSION
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
EN: AI ingestion pipeline (OCR -> NLP -> Classification) for ingested files.
VI: Pipeline AI cho ingest (OCR -> NLP -> Phân loại) cho các tệp đã ingest.
"""
import json
from pathlib import Path
from typing import Optional
from sqlalchemy.orm import Session

from app.services.audit import audit
from app.models import IngestedFile
from app.services.ai.ocr_adapter import run_ocr, OCRUnavailable
from app.services.ai.nlp_processor import normalize_text, sentence_split, keyword_extract
from app.services.ai.classifier import classify

AI_VERSION = "ai-pipeline-v1"


def _load_text_from_file(record: IngestedFile) -> str:
    path = Path(record.storage_path)
    if not path.exists():
        raise FileNotFoundError(f"Storage file missing: {path}")

    if record.mime_type.startswith("text/"):
        return path.read_text(encoding="utf-8", errors="ignore")

    if record.mime_type in {"image/png", "image/jpeg"}:
        return run_ocr(path)

    # fallback: try plain text read
    return path.read_text(encoding="utf-8", errors="ignore")


def process_record(db: Session, record_id: str, ocr_backend: Optional[str] = None):
    """
    EN: Process one ingested file and persist AI outputs.
    VI: Xử lý một tệp đã ingest và lưu kết quả AI.
    """
    record: Optional[IngestedFile] = db.query(IngestedFile).filter_by(id=record_id).first()
    if not record:
        raise ValueError(f"ingested_files record not found: {record_id}")

    audit("ingestion_ai_started", {"id": str(record.id)})

    try:
        raw_text = _load_text_from_file(record) if not ocr_backend else run_ocr(Path(record.storage_path), ocr_backend)
        norm_text = normalize_text(raw_text)
        sentences = sentence_split(norm_text)
        keywords = keyword_extract(norm_text)
        label, confidence, details = classify(norm_text)

        record.extracted_text = norm_text
        record.ai_result = {
            "sentences": sentences,
            "keywords": keywords,
            "classification": {
                "label": label,
                "confidence": confidence,
                "details": details,
            },
        }
        record.ai_version = AI_VERSION
        record.status = "ai_processed"
        db.add(record)
        db.commit()
        db.refresh(record)

        audit("ingestion_ai_completed", {"id": str(record.id), "label": label, "confidence": confidence})
        return record
    except Exception as exc:
        audit("ingestion_ai_failed", {"id": str(record.id), "error": str(exc)})
        raise

