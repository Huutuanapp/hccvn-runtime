# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/api/__init__.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): procedure_analysis, document_upload, workflow_training, legal_guidance
# Imports (VI): procedure_analysis, document_upload, workflow_training, legal_guidance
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
File Path: services/ai-procedure-service/app/api/__init__.py

Purpose (EN):
Expose FastAPI routers for AI procedure service endpoints.

Purpose (VI):
Công khai các router FastAPI cho endpoint của dịch vụ thủ tục AI.

Status: NEW FILE
"""

# Import (EN): Re-export routers for app inclusion
# Import (VI): Tái xuất các router để gắn vào ứng dụng
from app.api.procedure_analysis import router as procedure_analysis_router
from app.api.document_upload import router as document_upload_router
from app.api.workflow_training import router as workflow_training_router
from app.api.legal_guidance import router as legal_guidance_router

__all__ = [
    "procedure_analysis_router",
    "document_upload_router",
    "workflow_training_router",
    "legal_guidance_router",
]