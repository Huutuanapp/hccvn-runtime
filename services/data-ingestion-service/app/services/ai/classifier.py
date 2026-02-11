# ============================================
# File: hccvn-runtime/services/data-ingestion-service/app/services/ai/classifier.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing
# Imports (VI): typing
# Functions (EN): classify
# Functions (VI): classify
# Classes (EN): none
# Classes (VI): none
# Variables (EN): RULES
# Variables (VI): RULES
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
EN: Rule-based classifier stub with ML-ready interface.
VI: Phân loại dựa trên luật với giao diện sẵn sàng cho ML.
"""
from typing import Dict, Tuple

RULES = {
    "law": ["nghị định", "thông tư", "quy định", "luật"],
    "procedure": ["hồ sơ", "thủ tục", "đăng ký", "giấy tờ"],
    "uc": ["use case", "kịch bản", "tình huống"],
}


def classify(text: str) -> Tuple[str, float, Dict]:
    """
    EN: Simple keyword-based classification returning (label, confidence, details).
    VI: Phân loại dựa trên từ khóa trả về (nhãn, độ tin cậy, chi tiết).
    """
    text_lower = text.lower()
    scores: Dict[str, int] = {}
    for label, keywords in RULES.items():
        scores[label] = sum(1 for kw in keywords if kw in text_lower)
    best_label = max(scores, key=scores.get)
    total = sum(scores.values()) or 1
    confidence = scores[best_label] / total
    details = {"scores": scores}
    return best_label, confidence, details
