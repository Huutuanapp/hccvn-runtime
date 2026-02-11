# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/services/ai/document_analyzer.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pathlib, typing, app.schemas.analysis_result
# Imports (VI): pathlib, typing, app.schemas.analysis_result
# Functions (EN): none
# Functions (VI): none
# Classes (EN): DocumentAnalyzer
# Classes (VI): DocumentAnalyzer
# Variables (EN): __all__
# Variables (VI): __all__
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/ai-procedure-service/app/services/ai/document_analyzer.py

Purpose (EN):
Stubbed document analysis utility that simulates OCR + NLP extraction for business license paperwork.

Purpose (VI):
Tiện ích phân tích tài liệu dạng mô phỏng OCR + NLP cho hồ sơ cấp phép kinh doanh.

Status: NEW FILE (PLACEHOLDER / MOCK)
"""

# Import (EN): typing for clear signatures; Path for filesystem-safe paths
# Import (VI): typing cho chữ ký rõ ràng; Path cho đường dẫn hệ thống tệp an toàn
from pathlib import Path
from typing import Optional

# Import (EN): Schemas define structured outputs for analysis results
# Import (VI): Schema định nghĩa kết quả phân tích có cấu trúc
from app.schemas.analysis_result import DocumentAnalysisResult, ExtractedField, DocumentSection


class DocumentAnalyzer:
    """
    EN:
    - Purpose: Provide mock document analysis combining simple heuristics
    - Inputs: document_path (Path), optional procedure_hint (str)
    - Outputs: DocumentAnalysisResult with extracted fields and sections
    - Side Effects: Reads file metadata only; no heavy OCR in placeholder

    VI:
    - Mục đích: Cung cấp phân tích tài liệu mô phỏng bằng heuristic đơn giản
    - Đầu vào: document_path (Path), procedure_hint tùy chọn (str)
    - Đầu ra: DocumentAnalysisResult với trường và phần được trích xuất
    - Tác dụng phụ: Chỉ đọc siêu dữ liệu tệp; không OCR nặng trong bản mô phỏng
    """

    def __init__(self) -> None:
        # EN: Placeholder init; real implementation would load OCR/NLP models
        # VI: Khởi tạo mô phỏng; bản thực sẽ tải mô hình OCR/NLP
        self.engine_name = "mock-analyzer"

    def analyze(self, document_path: Path, procedure_hint: Optional[str] = None) -> DocumentAnalysisResult:
        """
        EN:
        - Purpose: Run lightweight mock extraction for the provided document
        - Inputs: document_path (Path to file), procedure_hint (optional code)
        - Outputs: DocumentAnalysisResult describing extracted metadata
        - Side Effects: None beyond reading file stats

        VI:
        - Mục đích: Thực thi trích xuất mô phỏng cho tài liệu cung cấp
        - Đầu vào: document_path (đường dẫn tệp), procedure_hint (mã tùy chọn)
        - Đầu ra: DocumentAnalysisResult mô tả siêu dữ liệu được trích xuất
        - Tác dụng phụ: Không có ngoại trừ đọc thông tin tệp
        """
        file_name = document_path.name
        fake_fields = [
            ExtractedField(name="company_name", value="Công ty TNHH Ví Dụ", confidence=0.82),
            ExtractedField(name="address", value="123 Đường ABC, Hà Nội", confidence=0.78),
            ExtractedField(name="procedure_code", value=procedure_hint or "BIZ_LICENSE_01", confidence=0.75),
        ]
        fake_sections = [
            DocumentSection(title="Header", content=f"File: {file_name}", confidence=0.7),
            DocumentSection(title="Body", content="Detected key fields and stamps", confidence=0.68),
        ]
        return DocumentAnalysisResult(
            document_name=file_name,
            procedure_hint=procedure_hint,
            extracted_fields=fake_fields,
            sections=fake_sections,
            engine=self.engine_name,
        )


__all__ = ["DocumentAnalyzer"]
