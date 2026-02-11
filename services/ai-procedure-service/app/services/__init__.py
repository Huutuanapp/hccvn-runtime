# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/services/__init__.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): storage_service, document_service, ai_analysis_service, workflow_service
# Imports (VI): storage_service, document_service, ai_analysis_service, workflow_service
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
File Path: services/ai-procedure-service/app/services/__init__.py

Purpose (EN):
Expose service layer classes for AI procedure processing (storage, documents, AI orchestration, workflow management).

Purpose (VI):
Công khai các lớp lớp dịch vụ cho xử lý thủ tục AI (lưu trữ, tài liệu, điều phối AI, quản lý quy trình).

Status: NEW FILE
"""

# Import (EN): Export service classes for convenient imports across the app
# Import (VI): Xuất các lớp dịch vụ để import thuận tiện trong ứng dụng
from app.services.storage_service import StorageService
from app.services.document_service import DocumentService
from app.services.ai_analysis_service import AIAnalysisService
from app.services.workflow_service import WorkflowService

__all__ = [
    "StorageService",
    "DocumentService",
    "AIAnalysisService",
    "WorkflowService",
]