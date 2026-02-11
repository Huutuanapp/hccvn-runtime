# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/schemas/__init__.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): procedure_input, analysis_result, workflow_schema
# Imports (VI): procedure_input, analysis_result, workflow_schema
# Functions (EN): none
# Functions (VI): none
# Classes (EN): none
# Classes (VI): none
# Variables (EN): __all__
# Variables (VI): __all__
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/ai-procedure-service/app/schemas/__init__.py

Purpose (EN):
Aggregate and expose Pydantic schemas used across AI Procedure Service APIs.

Purpose (VI):
Tập hợp và công khai các schema Pydantic được dùng trong API của Dịch vụ Thủ tục AI.

Status: NEW FILE
"""

# Import (EN): Re-export schema modules for convenience
# Import (VI): Tái xuất các module schema để tiện sử dụng
from app.schemas.procedure_input import ProcedureAnalysisRequest, DocumentUploadRequest
from app.schemas.analysis_result import (
    ExtractedField,
    DocumentSection,
    DocumentAnalysisResult,
    ProcedureClassification,
    LegalRequirement,
    CombinedAnalysis,
)
from app.schemas.workflow_schema import (
    WorkflowTemplateCreate,
    WorkflowTemplateResponse,
    TrainingDataCreate,
    TrainingDataResponse,
)

__all__ = [
    "ProcedureAnalysisRequest",
    "DocumentUploadRequest",
    "ExtractedField",
    "DocumentSection",
    "DocumentAnalysisResult",
    "ProcedureClassification",
    "LegalRequirement",
    "CombinedAnalysis",
    "WorkflowTemplateCreate",
    "WorkflowTemplateResponse",
    "TrainingDataCreate",
    "TrainingDataResponse",
]