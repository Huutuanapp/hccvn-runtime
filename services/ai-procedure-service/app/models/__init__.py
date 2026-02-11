# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/models/__init__.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): app.models.ai_procedure, app.models.document, app.models.workflow_template, app.models.training_data
# Imports (VI): app.models.ai_procedure, app.models.document, app.models.workflow_template, app.models.training_data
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
File Path: services/ai-procedure-service/app/models/__init__.py

Purpose (EN):
Models module initialization. Exports all database models.

Purpose (VI):
Khởi tạo module models. Xuất tất cả models cơ sở dữ liệu.

Status: NEW FILE
"""

# Import all models to make them available when importing from app.models
from app.models.ai_procedure import AIProcedure
from app.models.document import Document
from app.models.workflow_template import WorkflowTemplate
from app.models.training_data import TrainingData

__all__ = [
    "AIProcedure",
    "Document",
    "WorkflowTemplate",
    "TrainingData",
]