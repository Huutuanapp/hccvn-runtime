# ============================================
# File: hccvn-runtime/services/user-service/app/api/v1/routers/ai_models.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, sqlalchemy.orm, app.core.deps, app.schemas.feedback, app.services.model_service
# Imports (VI): fastapi, sqlalchemy.orm, app.core.deps, app.schemas.feedback, app.services.model_service
# Functions (EN): promote_model, get_model_info
# Functions (VI): promote_model, get_model_info
# Classes (EN): none
# Classes (VI): none
# Variables (EN): router
# Variables (VI): router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# =========================================================
# File Path: services/user-service/app/api/v1/routers/ai_models.py
# =========================================================
"""
AI Model Governance Router

EN:
- Human-in-the-loop model lifecycle.
- Promotion / inspection only.

VI:
- Quản trị vòng đời mô hình AI.
- Có yếu tố phê duyệt con người.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_db_session
from app.schemas.feedback import (
    ModelPromotionRequest,
    ModelPromotionResponse,
    ModelVersionInfo,
)
from app.services.model_service import ModelService

router = APIRouter(
    prefix="/ai/models",
    tags=["ai-models"],
)


@router.post(
    "/{version}/promote",
    response_model=ModelPromotionResponse,
    summary="Promote model version",
)
def promote_model(
    version: str,
    payload: ModelPromotionRequest,
    db: Session = Depends(get_current_db_session),
):
    service = ModelService(db)
    return service.promote(version, payload)


@router.get(
    "/{version}",
    response_model=ModelVersionInfo,
    summary="Get model version info",
)
def get_model_info(
    version: str,
    db: Session = Depends(get_current_db_session),
):
    service = ModelService(db)
    return service.get_info(version)