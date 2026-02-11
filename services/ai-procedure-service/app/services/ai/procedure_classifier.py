# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/services/ai/procedure_classifier.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, app.schemas.analysis_result
# Imports (VI): typing, app.schemas.analysis_result
# Functions (EN): none
# Functions (VI): none
# Classes (EN): ProcedureClassifier
# Classes (VI): ProcedureClassifier
# Variables (EN): __all__
# Variables (VI): __all__
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/ai-procedure-service/app/services/ai/procedure_classifier.py

Purpose (EN):
Stub classifier for determining procedure type from extracted content.

Purpose (VI):
Bộ phân loại mô phỏng xác định loại thủ tục từ nội dung đã trích xuất.

Status: NEW FILE (PLACEHOLDER)
"""

# Import (EN): typing for signatures
# Import (VI): typing cho chữ ký
from typing import Optional

# Import (EN): Analysis schemas provide structured classification results
# Import (VI): Schema phân tích cung cấp kết quả phân loại có cấu trúc
from app.schemas.analysis_result import ProcedureClassification


class ProcedureClassifier:
    """
    EN:
    - Purpose: Provide mock classification based on hints and keyword heuristics
    - Inputs: text_hint (str), procedure_hint (optional)
    - Outputs: ProcedureClassification with predicted code and confidence
    - Side Effects: None

    VI:
    - Mục đích: Cung cấp phân loại mô phỏng dựa trên gợi ý và heuristic từ khóa
    - Đầu vào: text_hint (str), procedure_hint (tùy chọn)
    - Đầu ra: ProcedureClassification với mã dự đoán và độ tin cậy
    - Tác dụng phụ: Không
    """

    def classify(self, text_hint: str, procedure_hint: Optional[str] = None) -> ProcedureClassification:
        """
        EN:
        - Purpose: Produce deterministic mock classification
        - Inputs: text_hint, procedure_hint
        - Outputs: ProcedureClassification
        - Side Effects: None

        VI:
        - Mục đích: Tạo phân loại mô phỏng xác định
        - Đầu vào: text_hint, procedure_hint
        - Đầu ra: ProcedureClassification
        - Tác dụng phụ: Không
        """
        predicted = procedure_hint or ("BIZ_LICENSE_RESUME" if "resume" in text_hint.lower() else "BIZ_LICENSE_01")
        confidence = 0.76 if procedure_hint else 0.65
        return ProcedureClassification(procedure_code=predicted, confidence=confidence)


__all__ = ["ProcedureClassifier"]
