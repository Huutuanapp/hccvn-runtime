# ============================================
# File: hccvn-runtime/services/data-ingestion-service/app/services/ai/nlp_processor.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): re, typing
# Imports (VI): re, typing
# Functions (EN): normalize_text, sentence_split, keyword_extract
# Functions (VI): normalize_text, sentence_split, keyword_extract
# Classes (EN): none
# Classes (VI): none
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
EN: Lightweight Vietnamese text normalization and keyword extraction.
VI: Chuẩn hóa văn bản tiếng Việt và trích xuất từ khóa đơn giản.
"""
import re
from typing import List, Dict


def normalize_text(text: str) -> str:
    """EN: Normalize whitespace and lowercase. VI: Chuẩn hóa khoảng trắng và chuyển về chữ thường."""
    text = text.strip()
    text = re.sub(r"\s+", " ", text)
    return text.lower()


def sentence_split(text: str) -> List[str]:
    """EN: Split sentences using simple punctuation rules. VI: Tách câu bằng dấu câu đơn giản."""
    parts = re.split(r"(?<=[.!?])\s+", text)
    return [p.strip() for p in parts if p.strip()]


def keyword_extract(text: str, top_k: int = 10) -> List[str]:
    """EN: Basic keyword extraction using term frequency. VI: Trích xuất từ khóa cơ bản bằng tần suất."""
    tokens = re.findall(r"[\wÀ-ỹ]+", text.lower())
    stopwords = set([
        "và", "là", "của", "cho", "trong", "được", "tại", "một", "các", "những", "với", "để", "khi",
    ])
    freq: Dict[str, int] = {}
    for tok in tokens:
        if tok in stopwords or len(tok) < 2:
            continue
        freq[tok] = freq.get(tok, 0) + 1
    ranked = sorted(freq.items(), key=lambda x: x[1], reverse=True)
    return [w for w, _ in ranked[:top_k]]
