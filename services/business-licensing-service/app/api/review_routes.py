# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/api/review_routes.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): uuid, fastapi, app.api.schemas, app.core.config, app.core.permissions.dependencies, app.core.permissions.matrix, app.core.db.database, app.services.review_service, app.services.state_machine_service
# Imports (VI): uuid, fastapi, app.api.schemas, app.core.config, app.core.permissions.dependencies, app.core.permissions.matrix, app.core.db.database, app.services.review_service, app.services.state_machine_service
# Functions (EN): _ensure_hitl_enabled, _to_response, create_review_task, list_review_queue, record_review_decision
# Functions (VI): _ensure_hitl_enabled, _to_response, create_review_task, list_review_queue, record_review_decision
# Classes (EN): none
# Classes (VI): none
# Variables (EN): router
# Variables (VI): router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File: services/business-licensing-service/app/api/review_routes.py
# PHASE 6 – HITL REVIEW ROUTER (ROUTING ONLY)
# ROUTING ONLY – NO BUSINESS LOGIC

"""
Review Workflow API Routes
Tuyến API quy trình rà soát

FastAPI router exposing human-in-the-loop review workflow.
Router FastAPI công bố luồng rà soát có con người tham gia.

ADDITIVE ONLY: Does not modify UC detection or existing Phase 5 audit logic.
CHỈ BỔ SUNG: Không sửa đổi phát hiện UC hoặc logic kiểm toán P5 hiện có.
"""

from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status

from app.api.schemas import (
    CreateReviewTaskRequest,
    ReviewDecisionRequest,
    ReviewQueueResponse,
    ReviewTaskResponse,
)
from app.core.config import get_settings
from app.core.permissions.dependencies import enforce_permission, get_current_role, role_to_actor
from app.core.permissions.matrix import Action, Role
from app.core.db.database import get_db
from app.services.review_service import (
    ReviewDecisionAction,
    ReviewService,
    ReviewServiceError,
)
from app.services.state_machine_service import ProcedureStatus

router = APIRouter(
    prefix="/reviews",
    tags=["reviews"],
    responses={
        400: {"description": "Bad Request / Yêu cầu không hợp lệ"},
        403: {"description": "Forbidden / Bị cấm"},
        404: {"description": "Not Found / Không tìm thấy"},
        503: {"description": "HITL disabled / HITL tắt"},
    },
)


def _ensure_hitl_enabled():
    settings = get_settings()
    if not getattr(settings, "HITL_ENABLED", False):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={"message": "HITL is disabled", "code": "HITL_DISABLED"},
        )
    return settings


def _to_response(task) -> ReviewTaskResponse:
    return ReviewTaskResponse(
        id=task.id,
        procedure_id=task.procedure_id,
        procedure_code=task.procedure_code,
        status=task.status,
        sla_due_at=task.sla_due_at,
        created_at=task.created_at,
        updated_at=task.updated_at,
        decision_action=task.decision_action,
        decision_reason=task.decision_reason,
        decided_by_role=task.decided_by_role,
    )


@router.post(
    "/tasks",
    response_model=ReviewTaskResponse,
    summary="Create review task / Tạo nhiệm vụ rà soát",
    description="Create or reuse a HITL review task for a procedure / Tạo hoặc dùng lại nhiệm vụ rà soát HITL cho thủ tục",
)
def create_review_task(
    request: CreateReviewTaskRequest,
    db=Depends(get_db),
    role: Role = Depends(get_current_role),
):
    settings = _ensure_hitl_enabled()
    enforce_permission(Action.REVIEW, role, status=ProcedureStatus.PENDING_REVIEW.value)

    service = ReviewService(db, sla_minutes=getattr(settings, "HITL_SLA_MINUTES", 30))
    task = service.create_review_task(request.procedure_id, request.procedure_code, role)
    return _to_response(task)


@router.get(
    "/queue",
    response_model=ReviewQueueResponse,
    summary="List review queue / Liệt kê hàng đợi rà soát",
    description="List active HITL review tasks ordered by SLA / Liệt kê nhiệm vụ rà soát HITL theo SLA",
)
def list_review_queue(
    db=Depends(get_db),
    role: Role = Depends(get_current_role),
):
    settings = _ensure_hitl_enabled()
    enforce_permission(Action.REVIEW, role, status=ProcedureStatus.PENDING_REVIEW.value)

    service = ReviewService(db, sla_minutes=getattr(settings, "HITL_SLA_MINUTES", 30))
    queue = service.list_queue()
    return ReviewQueueResponse(count=len(queue), tasks=[_to_response(t) for t in queue])


@router.post(
    "/tasks/{task_id}/decision",
    response_model=ReviewTaskResponse,
    summary="Record human decision / Ghi nhận quyết định con người",
    description="Record final human decision with mandatory reason / Ghi nhận quyết định cuối cùng với lý do bắt buộc",
)
def record_review_decision(
    task_id: UUID,
    request: ReviewDecisionRequest,
    db=Depends(get_db),
    role: Role = Depends(get_current_role),
):
    _ensure_hitl_enabled()

    # Enforce that final decision comes from human roles
    if role_to_actor(role).value != "HUMAN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"message": "Final decision must be human", "code": "HUMAN_ONLY"},
        )

    decision_value = request.decision.upper()
    try:
        decision = ReviewDecisionAction(decision_value)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"message": "Invalid decision", "code": "INVALID_DECISION"},
        )

    # Permission: APPROVE/REJECT mapping
    permission_action = Action.APPROVE if decision == ReviewDecisionAction.APPROVED else Action.REJECT
    enforce_permission(permission_action, role, status=ProcedureStatus.PENDING_REVIEW.value)

    service = ReviewService(db)
    try:
        task = service.record_decision(task_id=task_id, decision=decision, reason=request.reason, role=role)
    except ReviewServiceError as e:
        status_map = {
            "TASK_NOT_FOUND": status.HTTP_404_NOT_FOUND,
            "TASK_COMPLETED": status.HTTP_400_BAD_REQUEST,
            "REASON_REQUIRED": status.HTTP_400_BAD_REQUEST,
            "HUMAN_REQUIRED": status.HTTP_403_FORBIDDEN,
        }
        http_status = status_map.get(e.code, status.HTTP_400_BAD_REQUEST)
        raise HTTPException(status_code=http_status, detail={"message": e.message, "code": e.code})

    return _to_response(task)
