# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/services/ai/__init__.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): document_analyzer, procedure_classifier, legal_mapper, workflow_trainer, data_extractor
# Imports (VI): document_analyzer, procedure_classifier, legal_mapper, workflow_trainer, data_extractor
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
File Path: services/ai-procedure-service/app/services/ai/__init__.py

Purpose (EN):
Initialize AI module namespace for document analysis, classification, legal mapping, and workflow training utilities.

Purpose (VI):
Khởi tạo không gian tên mô-đun AI cho phân tích tài liệu, phân loại, ánh xạ pháp lý và huấn luyện quy trình.

Status: NEW FILE
"""

# Import (EN): Export key AI helper classes for convenient access
# Import (VI): Xuất các lớp AI chính để truy cập thuận tiện
from app.services.ai.document_analyzer import DocumentAnalyzer
from app.services.ai.procedure_classifier import ProcedureClassifier
from app.services.ai.legal_mapper import LegalMapper
from app.services.ai.workflow_trainer import WorkflowTrainer
from app.services.ai.data_extractor import DataExtractor

__all__ = [
    "DocumentAnalyzer",
    "ProcedureClassifier",
    "LegalMapper",
    "WorkflowTrainer",
    "DataExtractor",
]
