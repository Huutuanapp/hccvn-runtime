# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/services/ai/data_extractor.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, app.schemas.analysis_result
# Imports (VI): typing, app.schemas.analysis_result
# Functions (EN): none
# Functions (VI): none
# Classes (EN): DataExtractor
# Classes (VI): DataExtractor
# Variables (EN): __all__
# Variables (VI): __all__
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/ai-procedure-service/app/services/ai/data_extractor.py

Purpose (EN):
Lightweight data extraction helper that converts raw analysis into key/value pairs for downstream services.

Purpose (VI):
Trình hỗ trợ trích xuất dữ liệu nhẹ chuyển đổi phân tích thô thành cặp khóa/giá trị cho dịch vụ hạ lưu.

Status: NEW FILE (PLACEHOLDER)
"""

# Import (EN): typing for result typing
# Import (VI): typing cho kiểu kết quả
from typing import Dict, Any

# Import (EN): Analysis schemas for structured extraction
# Import (VI): Schema phân tích cho trích xuất có cấu trúc
from app.schemas.analysis_result import DocumentAnalysisResult


class DataExtractor:
    """
    EN:
    - Purpose: Convert DocumentAnalysisResult into flat dictionary payloads
    - Inputs: analysis_result (DocumentAnalysisResult)
    - Outputs: Dict[str, Any]
    - Side Effects: None

    VI:
    - Mục đích: Chuyển DocumentAnalysisResult thành payload dạng dict phẳng
    - Đầu vào: analysis_result (DocumentAnalysisResult)
    - Đầu ra: Dict[str, Any]
    - Tác dụng phụ: Không
    """

    def to_payload(self, analysis_result: DocumentAnalysisResult) -> Dict[str, Any]:
        """
        EN: Flatten extracted fields into dict for API responses.
        VI: Làm phẳng các trường trích xuất thành dict cho phản hồi API.
        """
        payload = {field.name: field.value for field in analysis_result.extracted_fields}
        payload.update({"engine": analysis_result.engine, "procedure_hint": analysis_result.procedure_hint})
        return payload


__all__ = ["DataExtractor"]
