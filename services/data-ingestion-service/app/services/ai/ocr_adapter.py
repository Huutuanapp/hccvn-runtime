# ============================================
# File: hccvn-runtime/services/data-ingestion-service/app/services/ai/ocr_adapter.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pathlib, typing
# Imports (VI): pathlib, typing
# Functions (EN): _tesseract_ocr, run_ocr
# Functions (VI): _tesseract_ocr, run_ocr
# Classes (EN): OCRUnavailable
# Classes (VI): OCRUnavailable
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
EN: OCR adapter with Tesseract backend only (rule-based, NO ML).
VI: Bộ chuyển đổi OCR chỉ dùng Tesseract (quy tắc, KHÔNG ML).

GOVERNANCE: PaddleOCR removed - ML inference violation.
"""
from pathlib import Path
from typing import Optional

# NO ML IMPORTS - GOVERNANCE FREEZE
# PaddleOCR = None  ← REMOVED

try:
    import pytesseract  # type: ignore
    from PIL import Image  # type: ignore
except Exception:  # pragma: no cover - optional
    pytesseract = None
    Image = None


class OCRUnavailable(Exception):
    """Raised when no OCR backend is available."""


def _tesseract_ocr(image_path: Path) -> str:
    if pytesseract is None or Image is None:
        raise OCRUnavailable("Tesseract (pytesseract) not installed")
    img = Image.open(image_path)
    return pytesseract.image_to_string(img, lang="vie")


def run_ocr(image_path: Path, backend: Optional[str] = None) -> str:
    """
    EN: Run OCR on the given image using Tesseract only (rule-based).
    VI: Chạy OCR trên tệp ảnh với Tesseract (quy tắc).
    
    GOVERNANCE: PaddleOCR removed - only rule-based Tesseract allowed.
    """
    # backend parameter ignored - only Tesseract supported
    try:
        return _tesseract_ocr(image_path)
    except OCRUnavailable:
        raise OCRUnavailable("Tesseract OCR not available. Install pytesseract+Pillow.")
