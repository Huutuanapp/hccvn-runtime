# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/schemas/analysis_result.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pydantic, typing
# Imports (VI): pydantic, typing
# Functions (EN): none
# Functions (VI): none
# Classes (EN): ExtractedField, DocumentSection, DocumentAnalysisResult, ProcedureClassification, LegalRequirement, CombinedAnalysis
# Classes (VI): ExtractedField, DocumentSection, DocumentAnalysisResult, ProcedureClassification, LegalRequirement, CombinedAnalysis
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/ai-procedure-service/app/schemas/analysis_result.py

Purpose (EN):
Pydantic schemas describing AI analysis outputs including extraction, classification, and legal mapping.

Purpose (VI):
Schema Pydantic mô tả đầu ra phân tích AI gồm trích xuất, phân loại và ánh xạ pháp lý.

Status: NEW FILE
"""

# Import (EN): BaseModel for validation; Field for metadata on attributes
# Import (VI): BaseModel cho xác thực; Field cho siêu dữ liệu thuộc tính
from pydantic import BaseModel, Field

# Import (EN): typing for structure
# Import (VI): typing cho cấu trúc
from typing import List, Dict, Any, Optional


class ExtractedField(BaseModel):
    """
    EN: Represents a single extracted field with confidence.
    VI: Đại diện một trường được trích xuất cùng độ tin cậy.
    """

    name: str = Field(..., description="Field name")
    value: Any = Field(..., description="Extracted value")
    confidence: float = Field(..., description="Confidence score 0-1")


class DocumentSection(BaseModel):
    """
    EN: High-level section summary.
    VI: Tóm tắt phần ở mức cao.
    """

    title: str
    content: str
    confidence: float


class DocumentAnalysisResult(BaseModel):
    """
    EN: Aggregated document analysis outputs.
    VI: Kết quả phân tích tài liệu tổng hợp.
    """

    document_id: Optional[str] = Field(None, description="Identifier for stored document")
    document_name: str
    procedure_hint: Optional[str] = None
    extracted_fields: List[ExtractedField]
    sections: List[DocumentSection]
    engine: str


class ProcedureClassification(BaseModel):
    """
    EN: Classification decision and confidence.
    VI: Quyết định phân loại và độ tin cậy.
    """

    procedure_code: str
    confidence: float


class LegalRequirement(BaseModel):
    """
    EN: Single legal requirement entry.
    VI: Một yêu cầu pháp lý.
    """

    code: str
    description: str
    mandatory: bool


class CombinedAnalysis(BaseModel):
    """
    EN:
    - Purpose: Consolidated view of analysis, classification, legal mapping, and payload
    - Inputs: Provided by service layer
    - Outputs: Structured object for API response
    - Side Effects: None

    VI:
    - Mục đích: Góc nhìn hợp nhất của phân tích, phân loại, ánh xạ pháp lý và payload
    - Đầu vào: Được cung cấp bởi lớp dịch vụ
    - Đầu ra: Đối tượng có cấu trúc cho phản hồi API
    - Tác dụng phụ: Không
    """

    document: DocumentAnalysisResult
    classification: ProcedureClassification
    legal_requirements: List[LegalRequirement]
    payload: Dict[str, Any]