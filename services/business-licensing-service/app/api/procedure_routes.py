# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/api/procedure_routes.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, uuid, fastapi, sqlalchemy.orm, app.core.db.database, app.core.permissions.matrix, app.core.permissions.dependencies, app.core.request_integrity, app.services.procedure_service, app.services.state_machine_service, app.api.schemas
# Imports (VI): typing, uuid, fastapi, sqlalchemy.orm, app.core.db.database, app.core.permissions.matrix, app.core.permissions.dependencies, app.core.request_integrity, app.services.procedure_service, app.services.state_machine_service, app.api.schemas
# Functions (EN): _map_service_error_to_http, _convert_to_response, _map_status_change_to_action, create_procedure, update_procedure, change_procedure_status, list_procedures, get_procedure_by_id, get_procedure_by_request_id, list_procedures_by_code, get_procedure_stats, submit_procedure_review, sign_procedure
# Functions (VI): _map_service_error_to_http, _convert_to_response, _map_status_change_to_action, create_procedure, update_procedure, change_procedure_status, list_procedures, get_procedure_by_id, get_procedure_by_request_id, list_procedures_by_code, get_procedure_stats, submit_procedure_review, sign_procedure
# Classes (EN): none
# Classes (VI): none
# Variables (EN): router
# Variables (VI): router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File: services/business-licensing-service/app/api/procedure_routes.py
# PHASE 7 – API LAYER (ROUTERS ONLY)
# HTTP ROUTING ONLY – NO BUSINESS LOGIC

"""
Procedure API Routes
Routes API thủ tục

FastAPI router for procedure management endpoints.
Router FastAPI cho các endpoint quản lý thủ tục.

Delegates all business logic to service layer.
Ủy quyền tất cả logic nghiệp vụ cho lớp dịch vụ.

NO BUSINESS LOGIC HERE - ROUTING ONLY.
KHÔNG CÓ LOGIC NGHIỆP VỤ Ở ĐÂY - CHỈ ROUTING.
"""

# IMPORT OVERVIEW (EN): Explain key imports for clarity and governance compliance
# IMPORT TỔNG QUAN (VI): Giải thích các import chính để tuân thủ quản trị
# typing.List/uuid.UUID: Type hints for collections and identifiers
# fastapi.APIRouter/Depends/HTTPException/status: Routing, DI, and HTTP errors
# sqlalchemy.orm.Session: Database session dependency
# app.core.db.database.get_db: Yields database sessions
# app.core.permissions.*: Role/action definitions and permission enforcement
# app.core.request_integrity: Idempotency validator for request_id
# app.services.*: Procedure service and state machine helpers
# app.api.schemas: Request/response DTOs for procedures
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.db.database import get_db
from app.core.permissions.matrix import Role, Action
from app.core.permissions.dependencies import get_current_role, enforce_permission, role_to_actor
from app.core.request_integrity import get_request_integrity_validator
from app.services.procedure_service import ProcedureService, ProcedureServiceError
from app.services.state_machine_service import ActorType, ProcedureStatus
from app.api.schemas import (
    CreateProcedureRequest,
    UpdateProcedureRequest,
    ChangeStatusRequest,
    ProcedureResponse,
    ErrorResponse,
    ValidationErrorDetail,
    ProcedureListResponse
)


router = APIRouter(
    prefix="/procedures",
    tags=["procedures"],
    responses={
        400: {"model": ErrorResponse, "description": "Bad Request / Yêu cầu không hợp lệ"},
        404: {"model": ErrorResponse, "description": "Not Found / Không tìm thấy"},
        500: {"model": ErrorResponse, "description": "Internal Server Error / Lỗi máy chủ nội bộ"}
    }
)


def _map_service_error_to_http(error: ProcedureServiceError) -> HTTPException:
    """
    Map business service error to HTTP exception.
    Ánh xạ lỗi dịch vụ nghiệp vụ sang ngoại lệ HTTP.

    Args:
        error: Service error / Lỗi dịch vụ

    Returns:
        HTTPException with appropriate status code / HTTPException với mã trạng thái phù hợp
    """
    # Map error codes to HTTP status codes
    status_code_map = {
        "PROCEDURE_NOT_FOUND": status.HTTP_404_NOT_FOUND,
        "UNKNOWN_PROCEDURE_CODE": status.HTTP_400_BAD_REQUEST,
        "VALIDATION_FAILED": status.HTTP_400_BAD_REQUEST,
        "INVALID_TRANSITION": status.HTTP_400_BAD_REQUEST,
    }

    http_status = status_code_map.get(error.code, status.HTTP_500_INTERNAL_SERVER_ERROR)

    # Format validation errors if present
    validation_errors = None
    if error.errors:
        validation_errors = [
            ValidationErrorDetail(
                field=err.field,
                message=err.message,
                code=err.code
            ).model_dump()
            for err in error.errors
        ]

    error_response = ErrorResponse(
        message=error.message,
        code=error.code,
        errors=validation_errors
    )

    return HTTPException(
        status_code=http_status,
        detail=error_response.model_dump()
    )


def _convert_to_response(procedure) -> ProcedureResponse:
    """
    Convert ORM model to response schema.
    Chuyển đổi model ORM sang schema phản hồi.

    Args:
        procedure: ORM procedure instance / Instance thủ tục ORM

    Returns:
        ProcedureResponse schema / Schema ProcedureResponse
    """
    return ProcedureResponse(
        id=procedure.id,
        request_id=procedure.request_id,
        procedure_code=procedure.procedure_code,
        status=procedure.status,
        payload=procedure.payload,
        created_at=procedure.created_at,
        updated_at=procedure.updated_at
    )


def _map_status_change_to_action(new_status: str) -> Action:
    """
    Map target status to a coarse-grained action for permission checks.
    Ánh xạ trạng thái đích sang hành động tổng quát để kiểm tra phân quyền.
    """
    try:
        target = ProcedureStatus(new_status)
    except ValueError:
        return Action.REVIEW

    if target in {ProcedureStatus.PENDING_REVIEW, ProcedureStatus.SUBMITTED_TO_BRO}:
        return Action.SUBMIT
    if target == ProcedureStatus.APPROVED:
        return Action.APPROVE
    if target == ProcedureStatus.REJECTED:
        return Action.REJECT
    return Action.REVIEW


@router.post(
    "",
    response_model=ProcedureResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create new procedure / Tạo thủ tục mới",
    description="Create a new business licensing procedure / Tạo thủ tục cấp phép kinh doanh mới"
)
def create_procedure(
    request: CreateProcedureRequest,
    db: Session = Depends(get_db),
    role: Role = Depends(get_current_role)
) -> ProcedureResponse:
    """
    Create new procedure with idempotency and audit logging.
    Tạo thủ tục mới với idempotency và ghi âm kiểm toán.

    PHASE 12: Enforces request_id uniqueness (idempotency) and audit logging.
    PHASE 12: Thực thi tính duy nhất của request_id (idempotency) và ghi âm kiểm toán.

    Delegates to service layer for business logic and validation.
    Ủy quyền cho lớp dịch vụ để xử lý logic nghiệp vụ và xác thực.

    Args:
        request: Creation request data / Dữ liệu yêu cầu tạo
        db: Database session / Phiên cơ sở dữ liệu

    Returns:
        Created procedure / Thủ tục đã tạo

    Raises:
        HTTPException: If creation fails / Nếu tạo thất bại
        HTTPException 409: If request_id is duplicate (idempotency) / Nếu request_id trùng lặp
    """
    try:
        service = ProcedureService(db)
        validator = get_request_integrity_validator(db)

        # Permission check at boundary
        enforce_permission(Action.CREATE, role)

        # PHASE 12: Check request_id uniqueness (idempotency)
        # PHASE 12: Kiểm tra tính duy nhất của request_id (idempotency)
        cached_procedure_id = validator.validate_request_id_uniqueness(
            request_id=request.request_id,
            procedure_code=request.procedure_code
        )

        if cached_procedure_id:
            # Duplicate request - return cached procedure
            # Yêu cầu trùng lặp - trả về thủ tục được lưu
            existing = service.get_procedure_by_id(
                procedure_code=request.procedure_code,
                procedure_id=cached_procedure_id
            )
            if existing:
                return _convert_to_response(existing)

        # Parse actor type
        actor = ActorType(request.actor.upper()) if request.actor else role_to_actor(role)

        # Delegate to service layer (includes audit logging)
        # PHASE 12: Service layer now includes audit logging and explicit transactions
        # PHASE 12: Lớp dịch vụ hiện bao gồm ghi âm kiểm toán và giao dịch rõ ràng
        procedure = service.create_procedure(
            procedure_code=request.procedure_code,
            request_id=request.request_id,
            payload=request.payload,
            actor=actor,
            role=role
        )

        # Record successful request
        # Ghi âm yêu cầu thành công
        validator.record_request_id(request.request_id, procedure.id)

        return _convert_to_response(procedure)

    except ProcedureServiceError as e:
        raise _map_service_error_to_http(e)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"message": f"Invalid actor type: {str(e)}", "code": "INVALID_ACTOR"}
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"message": "Internal server error", "code": "INTERNAL_ERROR"}
        )


@router.put(
    "/{procedure_id}",
    response_model=ProcedureResponse,
    summary="Update procedure data / Cập nhật dữ liệu thủ tục",
    description="Update existing procedure business data / Cập nhật dữ liệu nghiệp vụ thủ tục hiện có"
)
def update_procedure(
    procedure_id: UUID,
    request: UpdateProcedureRequest,
    procedure_code: str,
    db: Session = Depends(get_db),
    role: Role = Depends(get_current_role)
) -> ProcedureResponse:
    """
    Update procedure data.
    Cập nhật dữ liệu thủ tục.

    Delegates to service layer for business logic.
    Ủy quyền cho lớp dịch vụ để xử lý logic nghiệp vụ.

    Args:
        procedure_id: Procedure identifier / Định danh thủ tục
        request: Update request data / Dữ liệu yêu cầu cập nhật
        procedure_code: Procedure type code (query param) / Mã loại thủ tục (tham số query)
        db: Database session / Phiên cơ sở dữ liệu

    Returns:
        Updated procedure / Thủ tục đã cập nhật

    Raises:
        HTTPException: If update fails / Nếu cập nhật thất bại
    """
    try:
        service = ProcedureService(db)

        # Fetch current procedure for permission context
        current = service.get_procedure_by_id(
            procedure_code=procedure_code,
            procedure_id=procedure_id
        )
        if not current:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"message": f"Procedure not found: {procedure_id}", "code": "PROCEDURE_NOT_FOUND"}
            )

        enforce_permission(Action.UPDATE, role, current.status)

        # Delegate to service layer (includes audit logging and explicit transactions)
        # PHASE 12: Service layer now includes audit logging and explicit transactions
        # PHASE 12: Lớp dịch vụ hiện bao gồm ghi âm kiểm toán và giao dịch rõ ràng
        procedure = service.update_procedure(
            procedure_code=procedure_code,
            procedure_id=procedure_id,
            payload=request.payload,
            actor=ActorType.AI,
            role=role
        )

        return _convert_to_response(procedure)

    except ProcedureServiceError as e:
        raise _map_service_error_to_http(e)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"message": "Internal server error", "code": "INTERNAL_ERROR"}
        )


@router.patch(
    "/{procedure_id}/status",
    response_model=ProcedureResponse,
    summary="Change procedure status / Thay đổi trạng thái thủ tục",
    description="Change procedure status with state machine validation / Thay đổi trạng thái thủ tục với xác thực máy trạng thái"
)
def change_procedure_status(
    procedure_id: UUID,
    request: ChangeStatusRequest,
    procedure_code: str,
    db: Session = Depends(get_db),
    role: Role = Depends(get_current_role)
) -> ProcedureResponse:
    """
    Change procedure status.
    Thay đổi trạng thái thủ tục.

    Delegates to service layer for state machine validation.
    Ủy quyền cho lớp dịch vụ để xác thực máy trạng thái.

    Args:
        procedure_id: Procedure identifier / Định danh thủ tục
        request: Status change request / Yêu cầu thay đổi trạng thái
        procedure_code: Procedure type code (query param) / Mã loại thủ tục (tham số query)
        db: Database session / Phiên cơ sở dữ liệu

    Returns:
        Updated procedure / Thủ tục đã cập nhật

    Raises:
        HTTPException: If transition fails / Nếu chuyển đổi thất bại
    """
    try:
        service = ProcedureService(db)

        # Fetch current procedure for permission context
        current = service.get_procedure_by_id(
            procedure_code=procedure_code,
            procedure_id=procedure_id
        )
        if not current:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"message": f"Procedure not found: {procedure_id}", "code": "PROCEDURE_NOT_FOUND"}
            )

        permission_action = _map_status_change_to_action(request.new_status)
        enforce_permission(permission_action, role, current.status)

        # Parse actor type
        actor = ActorType(request.actor.upper()) if request.actor else role_to_actor(role)

        # Delegate to service layer (includes audit logging and explicit transactions)
        # PHASE 12: Service layer now includes audit logging and explicit transactions
        # PHASE 12: Lớp dịch vụ hiện bao gồm ghi âm kiểm toán và giao dịch rõ ràng
        procedure = service.change_procedure_status(
            procedure_code=procedure_code,
            procedure_id=procedure_id,
            new_status=request.new_status,
            actor=actor,
            role=role
        )

        return _convert_to_response(procedure)

    except ProcedureServiceError as e:
        raise _map_service_error_to_http(e)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"message": f"Invalid actor type: {str(e)}", "code": "INVALID_ACTOR"}
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"message": "Internal server error", "code": "INTERNAL_ERROR"}
        )


@router.get(
    "",
    response_model=ProcedureListResponse,
    summary="List procedures / Liệt kê thủ tục",
    description="List procedures across all types or filter by code / Liệt kê thủ tục theo tất cả loại hoặc lọc theo mã"
)
def list_procedures(
    procedure_code: Optional[str] = None,
    limit: Optional[int] = None,
    offset: Optional[int] = None,
    db: Session = Depends(get_db),
    role: Role = Depends(get_current_role)
) -> ProcedureListResponse:
    """
    List procedures across all types or by code.
    Liệt kê thủ tục theo tất cả loại hoặc theo mã.

    Args:
        procedure_code: Optional procedure code / Mã loại thủ tục tùy chọn
        db: Database session / Phiên cơ sở dữ liệu
        role: Current user role / Vai trò người dùng hiện tại

    Returns:
        List of procedures / Danh sách thủ tục
    """
    try:
        service = ProcedureService(db)

        # Permission check at boundary (READ action)
        enforce_permission(Action.READ, role)

        procedures = service.list_procedures(procedure_code)
        if offset:
            procedures = procedures[offset:]
        if limit:
            procedures = procedures[:limit]
        procedure_responses = [_convert_to_response(p) for p in procedures]

        return ProcedureListResponse(
            count=len(procedure_responses),
            procedures=procedure_responses
        )

    except ProcedureServiceError as e:
        raise _map_service_error_to_http(e)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"message": "Internal server error", "code": "INTERNAL_ERROR"}
        )


@router.get(
    "/{procedure_id}",
    response_model=ProcedureResponse,
    summary="Get procedure by ID / Lấy thủ tục theo ID",
    description="Retrieve procedure by its identifier / Truy xuất thủ tục theo định danh"
)
def get_procedure_by_id(
    procedure_id: UUID,
    procedure_code: Optional[str] = None,
    db: Session = Depends(get_db),
    role: Role = Depends(get_current_role)
) -> ProcedureResponse:
    """
    Get procedure by ID.
    Lấy thủ tục theo ID.

    Delegates to service layer for data retrieval.
    Ủy quyền cho lớp dịch vụ để truy xuất dữ liệu.

    Args:
        procedure_id: Procedure identifier / Định danh thủ tục
        procedure_code: Procedure type code (query param) / Mã loại thủ tục (tham số query)
        db: Database session / Phiên cơ sở dữ liệu
        role: Current user role / Vai trò người dùng hiện tại

    Returns:
        Procedure data / Dữ liệu thủ tục

    Raises:
        HTTPException: If not found or permission denied / Nếu không tìm thấy hoặc không có quyền
    """
    try:
        service = ProcedureService(db)

        # Permission check at boundary (READ action)
        # Kiểm tra quyền ở biên (hành động READ)
        enforce_permission(Action.READ, role)

        # Delegate to service layer
        if procedure_code:
            procedure = service.get_procedure_by_id(
                procedure_code=procedure_code,
                procedure_id=procedure_id
            )
        else:
            procedure = None
            for code in service.PROCEDURE_REPOSITORY_MAP.keys():
                try:
                    procedure = service.get_procedure_by_id(
                        procedure_code=code,
                        procedure_id=procedure_id
                    )
                    if procedure:
                        break
                except ProcedureServiceError:
                    continue

        if not procedure:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"message": f"Procedure not found: {procedure_id}", "code": "PROCEDURE_NOT_FOUND"}
            )

        return _convert_to_response(procedure)

    except ProcedureServiceError as e:
        raise _map_service_error_to_http(e)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"message": "Internal server error", "code": "INTERNAL_ERROR"}
        )


@router.get(
    "/by-request/{request_id}",
    response_model=ProcedureResponse,
    summary="Get procedure by request ID / Lấy thủ tục theo request ID",
    description="Retrieve procedure by request identifier / Truy xuất thủ tục theo định danh yêu cầu"
)
def get_procedure_by_request_id(
    request_id: UUID,
    procedure_code: str,
    db: Session = Depends(get_db),
    role: Role = Depends(get_current_role)
) -> ProcedureResponse:
    """
    Get procedure by request ID.
    Lấy thủ tục theo request ID.

    Delegates to service layer for data retrieval.
    Ủy quyền cho lớp dịch vụ để truy xuất dữ liệu.

    Args:
        request_id: Request identifier / Định danh yêu cầu
        procedure_code: Procedure type code (query param) / Mã loại thủ tục (tham số query)
        db: Database session / Phiên cơ sở dữ liệu
        role: Current user role / Vai trò người dùng hiện tại

    Returns:
        Procedure data / Dữ liệu thủ tục

    Raises:
        HTTPException: If not found or permission denied / Nếu không tìm thấy hoặc không có quyền
    """
    try:
        service = ProcedureService(db)

        # Permission check at boundary (READ action)
        # Kiểm tra quyền ở biên (hành động READ)
        enforce_permission(Action.READ, role)

        # Delegate to service layer
        procedure = service.get_procedure_by_request_id(
            procedure_code=procedure_code,
            request_id=request_id
        )

        if not procedure:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"message": f"Procedure not found for request: {request_id}", "code": "PROCEDURE_NOT_FOUND"}
            )

        return _convert_to_response(procedure)

    except ProcedureServiceError as e:
        raise _map_service_error_to_http(e)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"message": "Internal server error", "code": "INTERNAL_ERROR"}
        )


@router.get(
    "/by-code/{procedure_code}",
    response_model=ProcedureListResponse,
    summary="List procedures by code / Liệt kê thủ tục theo mã",
    description="List all procedures of specific type / Liệt kê tất cả thủ tục của loại cụ thể"
)
def list_procedures_by_code(
    procedure_code: str,
    db: Session = Depends(get_db),
    role: Role = Depends(get_current_role)
) -> ProcedureListResponse:
    """
    List procedures by code.
    Liệt kê thủ tục theo mã.

    Delegates to service layer for data retrieval.
    Ủy quyền cho lớp dịch vụ để truy xuất dữ liệu.

    Args:
        procedure_code: Procedure type code / Mã loại thủ tục
        db: Database session / Phiên cơ sở dữ liệu
        role: Current user role / Vai trò người dùng hiện tại

    Returns:
        List of procedures / Danh sách thủ tục

    Raises:
        HTTPException: If retrieval fails or permission denied / Nếu truy xuất thất bại hoặc không có quyền
    """
    try:
        service = ProcedureService(db)

        # Permission check at boundary (READ action)
        # Kiểm tra quyền ở biên (hành động READ)
        enforce_permission(Action.READ, role)

        # Delegate to service layer
        procedures = service.list_procedures_by_code(procedure_code)

        procedure_responses = [_convert_to_response(p) for p in procedures]

        return ProcedureListResponse(
            count=len(procedure_responses),
            procedures=procedure_responses
        )

    except ProcedureServiceError as e:
        raise _map_service_error_to_http(e)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"message": "Internal server error", "code": "INTERNAL_ERROR"}
        )


@router.get(
    "/stats",
    summary="Get procedure statistics / Lấy thống kê thủ tục",
    description="Aggregate statistics for procedures / Thống kê tổng hợp cho thủ tục"
)
def get_procedure_stats(
    db: Session = Depends(get_db),
    role: Role = Depends(get_current_role)
) -> dict:
    """
    Get procedure statistics.
    Lấy thống kê thủ tục.

    Returns aggregate counts by status and type.
    Trả về số lượng tổng hợp theo trạng thái và loại.
    """
    try:
        enforce_permission(Action.READ, role)

        service = ProcedureService(db)
        stats = service.get_procedure_statistics()

        return {
            "total": stats.get("total", 0),
            "by_status": stats.get("by_status", {}),
            "by_code": stats.get("by_code", {}),
            "recent_count_7d": stats.get("recent_count_7d", 0)
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"message": "Failed to retrieve statistics", "code": "STATS_ERROR"}
        )


@router.post(
    "/{procedure_id}/review",
    summary="Submit procedure review / Nộp rà soát thủ tục",
    description="Submit review decision for procedure / Nộp quyết định rà soát cho thủ tục"
)
def submit_procedure_review(
    procedure_id: UUID,
    decision: str,
    reason: Optional[str] = None,
    db: Session = Depends(get_db),
    role: Role = Depends(get_current_role)
) -> dict:
    """
    Submit review decision for procedure (delegates to review service).
    Nộp quyết định rà soát cho thủ tục (ủy quyền cho dịch vụ rà soát).
    """
    try:
        from app.services.review_service import ReviewService, ReviewDecisionAction
        from app.core.permissions.dependencies import role_to_actor

        # Validate decision
        decision_upper = decision.upper()
        try:
            decision_enum = ReviewDecisionAction(decision_upper)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"message": "Invalid decision", "code": "INVALID_DECISION"}
            )

        # Permission check
        permission_action = Action.APPROVE if decision_enum == ReviewDecisionAction.APPROVED else Action.REJECT
        enforce_permission(permission_action, role, status=ProcedureStatus.PENDING_REVIEW.value)

        # Human-only check
        if role_to_actor(role).value != "HUMAN":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={"message": "Final decision must be human", "code": "HUMAN_ONLY"}
            )

        # Delegate to review service
        review_service = ReviewService(db)
        # Find or create review task for this procedure
        task = review_service.create_review_task(procedure_id, "PROCEDURE", role)
        task = review_service.record_decision(task_id=task.id, decision=decision_enum, reason=reason or "", role=role)

        return {
            "procedure_id": str(procedure_id),
            "decision": decision_upper,
            "reason": reason,
            "status": "reviewed"
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"message": "Failed to submit review", "code": "REVIEW_ERROR"}
        )


@router.post(
    "/{procedure_id}/sign",
    summary="Sign procedure / Ký thủ tục",
    description="Digitally sign procedure document / Ký số tài liệu thủ tục"
)
def sign_procedure(
    procedure_id: UUID,
    db: Session = Depends(get_db),
    role: Role = Depends(get_current_role)
) -> dict:
    """
    Sign procedure document (placeholder for digital signature integration).
    Ký tài liệu thủ tục (placeholder cho tích hợp chữ ký số).
    """
    try:
        # Permission check
        enforce_permission(Action.APPROVE, role)

        service = ProcedureService(db)
        procedure = service.get_procedure_by_id("PROCEDURE", procedure_id)

        if not procedure:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"message": f"Procedure not found: {procedure_id}", "code": "PROCEDURE_NOT_FOUND"}
            )

        # TODO: Integrate with digital signature service
        # For now, return success placeholder
        now_iso = datetime.utcnow().isoformat()
        return {
            "procedure_id": str(procedure_id),
            "signed": True,
            "signed_at": now_iso,
            "signed_by_role": role.value,
            "signature_method": "USB_TOKEN",  # Placeholder
            "status": "signed"
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"message": "Failed to sign procedure", "code": "SIGN_ERROR"}
        )
