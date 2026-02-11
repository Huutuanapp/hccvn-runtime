# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/api/v1/case_routes.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, typing, app.services.case_query_service
# Imports (VI): fastapi, typing, app.services.case_query_service
# Functions (EN): get_case_by_procedure_id, get_case_by_registration_id, get_case_by_amendment_id, get_case_by_termination_id, get_case_by_authorization_id, check_case_exists
# Functions (VI): get_case_by_procedure_id, get_case_by_registration_id, get_case_by_amendment_id, get_case_by_termination_id, get_case_by_authorization_id, check_case_exists
# Classes (EN): none
# Classes (VI): none
# Variables (EN): router
# Variables (VI): router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/business-licensing-service/app/api/v1/case_routes.py

Purpose (EN):
Read-only REST API routes for case/procedure queries.
Returns frozen case view snapshots in JSON format.

Purpose (VI):
Các tuyến đường API REST chỉ đọc để truy vấn hồ sơ/thủ tục.
Trả về ảnh chụp hồ sơ bất biến dưới định dạng JSON.

ADDITIVE ONLY - No endpoint modifications to existing routers.
CHỈ BỔ SUNG - Không sửa đổi endpoint của các bộ định tuyến hiện có.
"""

from fastapi import APIRouter, HTTPException
from typing import Optional
from app.services.case_query_service import CaseQueryService

router = APIRouter(
    prefix="/api/v1/cases",
    tags=["case-query"],
    responses={404: {"description": "Case not found"}}
)


@router.get("/procedure/{procedure_id}")
async def get_case_by_procedure_id(procedure_id: str):
    """
    Retrieve case view by procedure ID.
    Returns frozen case snapshot with all available information.
    
    Lấy ảnh chụp hồ sơ bằng ID thủ tục.
    Trả về ảnh chụp hồ sơ bất biến với tất cả thông tin sẵn có.
    """
    case = CaseQueryService.get_case_by_procedure_id(procedure_id)
    if not case:
        raise HTTPException(status_code=404, detail=f"Procedure {procedure_id} not found")
    
    return {
        "procedure_id": case.procedure_id,
        "procedure_type": case.procedure_type,
        "status": case.status,
        "created_at": case.created_at.isoformat() if case.created_at else None,
        "submitted_at": case.submitted_at.isoformat() if case.submitted_at else None,
        "completed_at": case.completed_at.isoformat() if case.completed_at else None,
        "registration_id": case.registration_id,
        "enterprise_name": case.enterprise_name,
        "tin": case.tin,
        "registered_address": case.registered_address,
        "submitter_citizen_id": case.submitter_citizen_id,
        "submitter_full_name": case.submitter_full_name,
        "request_summary": case.request_summary,
        "beneficial_owners": [
            {
                "citizen_id": owner.citizen_id,
                "full_name": owner.full_name,
                "ownership_percentage": owner.ownership_percentage,
                "control_method": owner.control_method
            }
            for owner in case.beneficial_owners
        ],
        "business_lines": [
            {
                "code": line.code,
                "description_vi": line.description_vi,
                "description_en": line.description_en,
                "is_licensed": line.is_licensed
            }
            for line in case.business_lines
        ],
        "result_status": case.result_status,
        "deficiencies": [
            {
                "code": d.code,
                "category": d.category,
                "description_vi": d.description_vi,
                "instruction_vi": d.instruction_vi
            }
            for d in case.deficiencies
        ],
        "validation_passed": case.validation_passed,
        "validation_errors": case.validation_errors,
        "signing_status": case.signing_status
    }


@router.get("/registration/{registration_id}")
async def get_case_by_registration_id(registration_id: str):
    """
    Retrieve case view by registration ID (UC-01).
    """
    case = CaseQueryService.get_case_by_registration_id(registration_id)
    if not case:
        raise HTTPException(status_code=404, detail=f"Registration {registration_id} not found")
    
    return {
        "procedure_id": case.procedure_id,
        "procedure_type": case.procedure_type,
        "status": case.status,
        "registration_id": case.registration_id,
        "result_status": case.result_status,
        "validation_passed": case.validation_passed,
        "validation_errors": case.validation_errors
    }


@router.get("/amendment/{amendment_id}")
async def get_case_by_amendment_id(amendment_id: str):
    """
    Retrieve case view by amendment ID (UC-02).
    """
    case = CaseQueryService.get_case_by_amendment_id(amendment_id)
    if not case:
        raise HTTPException(status_code=404, detail=f"Amendment {amendment_id} not found")
    
    return {
        "procedure_id": case.procedure_id,
        "procedure_type": case.procedure_type,
        "status": case.status,
        "amendment_id": amendment_id,
        "result_status": case.result_status,
        "validation_passed": case.validation_passed
    }


@router.get("/termination/{termination_id}")
async def get_case_by_termination_id(termination_id: str):
    """
    Retrieve case view by termination ID (UC-03).
    """
    case = CaseQueryService.get_case_by_termination_id(termination_id)
    if not case:
        raise HTTPException(status_code=404, detail=f"Termination {termination_id} not found")
    
    return {
        "procedure_id": case.procedure_id,
        "procedure_type": case.procedure_type,
        "status": case.status,
        "termination_id": termination_id,
        "result_status": case.result_status,
        "validation_passed": case.validation_passed
    }


@router.get("/authorization/{authorization_id}")
async def get_case_by_authorization_id(authorization_id: str):
    """
    Retrieve case view by authorization ID (UC-04).
    """
    case = CaseQueryService.get_case_by_authorization_id(authorization_id)
    if not case:
        raise HTTPException(status_code=404, detail=f"Authorization {authorization_id} not found")
    
    return {
        "procedure_id": case.procedure_id,
        "procedure_type": case.procedure_type,
        "status": case.status,
        "authorization_id": authorization_id,
        "result_status": case.result_status,
        "validation_passed": case.validation_passed
    }


@router.get("/exists/{procedure_id}")
async def check_case_exists(procedure_id: str):
    """
    Quick check if case exists.
    """
    exists = CaseQueryService.case_exists(procedure_id)
    return {
        "procedure_id": procedure_id,
        "exists": exists
    }