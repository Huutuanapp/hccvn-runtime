# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/api/legal_guidance.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, app.services.ai.legal_mapper, app.schemas.analysis_result
# Imports (VI): fastapi, app.services.ai.legal_mapper, app.schemas.analysis_result
# Functions (EN): list_legal_requirements
# Functions (VI): list_legal_requirements
# Classes (EN): none
# Classes (VI): none
# Variables (EN): router, legal_mapper
# Variables (VI): router, legal_mapper
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/ai-procedure-service/app/api/legal_guidance.py

Purpose (EN):
FastAPI routes for retrieving legal requirement checklists derived from AI mapping.

Purpose (VI):
Các tuyến FastAPI để lấy danh sách yêu cầu pháp lý được AI ánh xạ.

Status: NEW FILE
"""

# Import (EN): APIRouter for defining routes
# Import (VI): APIRouter để định nghĩa tuyến
from fastapi import APIRouter

# Import (EN): Legal mapper generates checklist items
# Import (VI): Bộ ánh xạ pháp lý tạo danh sách kiểm tra
from app.services.ai.legal_mapper import LegalMapper

# Import (EN): Schema for returning legal requirements
# Import (VI): Schema trả về yêu cầu pháp lý
from app.schemas.analysis_result import LegalRequirement

router = APIRouter(prefix="/legal", tags=["legal-guidance"])

legal_mapper = LegalMapper()


@router.get("/requirements", response_model=list[LegalRequirement])
def list_legal_requirements(procedure_code: str) -> list[LegalRequirement]:
    """
    EN:
    - Purpose: Provide a quick legal checklist for a procedure code
    - Inputs: procedure_code query param
    - Outputs: List of LegalRequirement
    - Side Effects: None

    VI:
    - Mục đích: Cung cấp danh sách kiểm tra pháp lý nhanh cho mã thủ tục
    - Đầu vào: tham số query procedure_code
    - Đầu ra: Danh sách LegalRequirement
    - Tác dụng phụ: Không
    """
    return legal_mapper.map_requirements(procedure_code)
