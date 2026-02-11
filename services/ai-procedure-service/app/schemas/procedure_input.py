# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/schemas/procedure_input.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pydantic, typing
# Imports (VI): pydantic, typing
# Functions (EN): none
# Functions (VI): none
# Classes (EN): ProcedureAnalysisRequest, DocumentUploadRequest
# Classes (VI): ProcedureAnalysisRequest, DocumentUploadRequest
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/ai-procedure-service/app/schemas/procedure_input.py

Purpose (EN):
Input schemas for AI procedure analysis and document upload endpoints.

Purpose (VI):
Schema đầu vào cho các endpoint phân tích thủ tục AI và tải tài liệu lên.

Status: NEW FILE
"""

# Import (EN): BaseModel for Pydantic validation; Field for metadata
# Import (VI): BaseModel cho xác thực Pydantic; Field cho siêu dữ liệu
from pydantic import BaseModel, Field

# Import (EN): typing for optional hints
# Import (VI): typing cho gợi ý tùy chọn
from typing import Optional, Dict, Any


class ProcedureAnalysisRequest(BaseModel):
    """
    EN:
    - Purpose: Payload for requesting AI analysis on an existing stored document
    - Inputs: document_id (str), procedure_hint (optional)
    - Outputs: Validated request payload
    - Side Effects: None

    VI:
    - Mục đích: Payload yêu cầu phân tích AI trên tài liệu đã lưu
    - Đầu vào: document_id (str), procedure_hint (tùy chọn)
    - Đầu ra: Payload đã được xác thực
    - Tác dụng phụ: Không
    """

    document_id: str = Field(..., description="Stored document identifier")
    procedure_hint: Optional[str] = Field(None, description="Optional procedure code hint")


class DocumentUploadRequest(BaseModel):
    """
    EN:
    - Purpose: Payload for uploading a base64 or raw text document content
    - Inputs: filename (str), content (str), procedure_hint (optional), metadata (dict)
    - Outputs: Validated upload request
    - Side Effects: None directly; storage handled downstream

    VI:
    - Mục đích: Payload tải nội dung tài liệu dạng base64 hoặc text
    - Đầu vào: filename (str), content (str), procedure_hint (tùy chọn), metadata (dict)
    - Đầu ra: Yêu cầu tải lên đã xác thực
    - Tác dụng phụ: Không trực tiếp; lưu trữ xử lý ở lớp dưới
    """

    filename: str = Field(..., description="Original file name")
    content: str = Field(..., description="Base64 or raw text content")
    procedure_hint: Optional[str] = Field(None, description="Procedure code hint")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional document metadata")