# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/services/ai_analysis_service.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, app.services.ai.document_analyzer, app.services.ai.procedure_classifier, app.services.ai.legal_mapper, app.services.ai.data_extractor, app.schemas.analysis_result
# Imports (VI): typing, app.services.ai.document_analyzer, app.services.ai.procedure_classifier, app.services.ai.legal_mapper, app.services.ai.data_extractor, app.schemas.analysis_result
# Functions (EN): none
# Functions (VI): none
# Classes (EN): AIAnalysisService
# Classes (VI): AIAnalysisService
# Variables (EN): __all__
# Variables (VI): __all__
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/ai-procedure-service/app/services/ai_analysis_service.py

Purpose (EN):
Coordinate document analysis, classification, legal mapping, and payload extraction for AI-guided procedures.

Purpose (VI):
Điều phối phân tích tài liệu, phân loại, ánh xạ pháp lý và trích xuất payload cho thủ tục có AI hướng dẫn.

Status: NEW FILE
"""

# Import (EN): typing for clarity of optional hints
# Import (VI): typing để rõ ràng cho gợi ý tùy chọn
from typing import Optional

# Import (EN): Analysis helpers performing mock AI tasks
# Import (VI): Trình trợ giúp phân tích thực hiện tác vụ AI mô phỏng
from app.services.ai.document_analyzer import DocumentAnalyzer
from app.services.ai.procedure_classifier import ProcedureClassifier
from app.services.ai.legal_mapper import LegalMapper
from app.services.ai.data_extractor import DataExtractor

# Import (EN): Structured schemas for returning results
# Import (VI): Schema có cấu trúc để trả kết quả
from app.schemas.analysis_result import (
    DocumentAnalysisResult,
    ProcedureClassification,
    LegalRequirement,
    CombinedAnalysis,
)


class AIAnalysisService:
    """
    EN:
    - Purpose: Orchestrate placeholder AI pipeline for documents
    - Inputs: document_path (str/Path), optional procedure_hint
    - Outputs: CombinedAnalysis schema
    - Side Effects: Reads file metadata only (placeholder)

    VI:
    - Mục đích: Điều phối pipeline AI mô phỏng cho tài liệu
    - Đầu vào: document_path (str/Path), procedure_hint tùy chọn
    - Đầu ra: Schema CombinedAnalysis
    - Tác dụng phụ: Chỉ đọc siêu dữ liệu tệp (mô phỏng)
    """

    def __init__(
        self,
        analyzer: Optional[DocumentAnalyzer] = None,
        classifier: Optional[ProcedureClassifier] = None,
        legal_mapper: Optional[LegalMapper] = None,
        extractor: Optional[DataExtractor] = None,
    ) -> None:
        self.analyzer = analyzer or DocumentAnalyzer()
        self.classifier = classifier or ProcedureClassifier()
        self.legal_mapper = legal_mapper or LegalMapper()
        self.extractor = extractor or DataExtractor()

    def analyze_document(self, document_path, procedure_hint: Optional[str] = None) -> CombinedAnalysis:
        """
        EN:
        - Purpose: Run mock AI pipeline and return consolidated analysis
        - Inputs: document_path (Path or str), procedure_hint (optional)
        - Outputs: CombinedAnalysis
        - Side Effects: Reads local file metadata (placeholder)

        VI:
        - Mục đích: Chạy pipeline AI mô phỏng và trả về phân tích hợp nhất
        - Đầu vào: document_path (Path hoặc str), procedure_hint (tùy chọn)
        - Đầu ra: CombinedAnalysis
        - Tác dụng phụ: Đọc siêu dữ liệu tệp cục bộ (mô phỏng)
        """
        # Normalize input to Path to avoid attribute errors when passing str
        from pathlib import Path as _Path
        doc_path = document_path if isinstance(document_path, _Path) else _Path(document_path)

        doc_result: DocumentAnalysisResult = self.analyzer.analyze(doc_path, procedure_hint)
        classification: ProcedureClassification = self.classifier.classify(
            text_hint=" ".join([f.value for f in doc_result.extracted_fields]),
            procedure_hint=doc_result.procedure_hint,
        )
        legal: list[LegalRequirement] = self.legal_mapper.map_requirements(classification.procedure_code)
        payload = self.extractor.to_payload(doc_result)
        return CombinedAnalysis(
            document=doc_result,
            classification=classification,
            legal_requirements=legal,
            payload=payload,
        )


__all__ = ["AIAnalysisService"]
