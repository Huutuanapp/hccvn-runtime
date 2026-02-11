# ============================================
# File: hccvn-runtime/services/user-service/app/api/v1/routers/ai_datasets.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, sqlalchemy.orm, app.core.deps, app.schemas.feedback, app.services.dataset_service
# Imports (VI): fastapi, sqlalchemy.orm, app.core.deps, app.schemas.feedback, app.services.dataset_service
# Functions (EN): get_dataset
# Functions (VI): get_dataset
# Classes (EN): none
# Classes (VI): none
# Variables (EN): router
# Variables (VI): router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# =========================================================
# File Path: services/user-service/app/api/v1/routers/ai_datasets.py
# =========================================================
"""
AI Dataset Governance Router

EN:
- Dataset inspection only.
- Knowledge artifact, not user asset.

VI:
- Quản trị tập dữ liệu AI.
- Là tài sản tri thức, không phải dữ liệu người dùng.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_db_session
from app.schemas.feedback import DatasetVersionInfo
from app.services.dataset_service import DatasetService

router = APIRouter(
    prefix="/ai/datasets",
    tags=["ai-datasets"],
)


@router.get(
    "/{version}",
    response_model=DatasetVersionInfo,
    summary="Get dataset version info",
)
def get_dataset(
    version: str,
    db: Session = Depends(get_current_db_session),
):
    service = DatasetService(db)
    return service.get_info(version)