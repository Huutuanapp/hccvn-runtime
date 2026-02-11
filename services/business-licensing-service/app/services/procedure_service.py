# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/procedure_service.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, uuid, datetime, sqlalchemy.orm, sqlalchemy, app.services.state_machine_service, app.services.validation_service, app.models.capital_change_db, app.models.change_business_lines_db, app.models.dissolution_db, app.models.headquarters_change_db, app.models.legal_representative_change_db, app.models.member_shareholder_change_db, app.models.resumption_db, app.models.temporary_suspension_db, app.services.repositories.capital_change_repository, app.services.repositories.change_business_lines_repository, app.services.repositories.dissolution_repository, app.services.repositories.headquarters_change_repository, app.services.repositories.legal_representative_change_repository, app.services.repositories.member_shareholder_change_repository, app.services.repositories.resumption_repository, app.services.repositories.temporary_suspension_repository, app.core.transaction_manager, app.core.audit_logger, app.core.permissions.matrix
# Imports (VI): typing, uuid, datetime, sqlalchemy.orm, sqlalchemy, app.services.state_machine_service, app.services.validation_service, app.models.capital_change_db, app.models.change_business_lines_db, app.models.dissolution_db, app.models.headquarters_change_db, app.models.legal_representative_change_db, app.models.member_shareholder_change_db, app.models.resumption_db, app.models.temporary_suspension_db, app.services.repositories.capital_change_repository, app.services.repositories.change_business_lines_repository, app.services.repositories.dissolution_repository, app.services.repositories.headquarters_change_repository, app.services.repositories.legal_representative_change_repository, app.services.repositories.member_shareholder_change_repository, app.services.repositories.resumption_repository, app.services.repositories.temporary_suspension_repository, app.core.transaction_manager, app.core.audit_logger, app.core.permissions.matrix
# Functions (EN): none
# Functions (VI): none
# Classes (EN): ProcedureServiceError, ProcedureService
# Classes (VI): ProcedureServiceError, ProcedureService
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File: services/business-licensing-service/app/services/procedure_service.py
# PHASE 6 – SERVICE LAYER (BUSINESS RULES)
# BUSINESS LOGIC ONLY – ORCHESTRATION AND TRANSACTION BOUNDARIES

"""
Procedure Service
Dịch vụ thủ tục

Business orchestration layer for procedure management.
Lớp điều phối nghiệp vụ cho quản lý thủ tục.

Coordinates validation, state transitions, and data persistence.
Phối hợp xác thực, chuyển đổi trạng thái và lưu trữ dữ liệu.

Enforces transaction boundaries and business rules.
Thực thi ranh giới giao dịch và quy tắc nghiệp vụ.
"""

from typing import Dict, List, Optional, Any
from uuid import UUID, uuid4
from datetime import datetime, timezone

from sqlalchemy.orm import Session
from sqlalchemy import inspect

from app.services.state_machine_service import StateMachineService, ActorType, ProcedureStatus
from app.services.validation_service import ValidationService, ValidationError
from app.models.capital_change_db import CapitalChange
from app.models.change_business_lines_db import ChangeBusinessLines
from app.models.dissolution_db import Dissolution
from app.models.headquarters_change_db import HeadquartersChange
from app.models.legal_representative_change_db import LegalRepresentativeChange
from app.models.member_shareholder_change_db import MemberShareholderChange
from app.models.resumption_db import Resumption
from app.models.temporary_suspension_db import TemporarySuspension
from app.services.repositories.capital_change_repository import CapitalChangeRepository
from app.services.repositories.change_business_lines_repository import ChangeBusinessLinesRepository
from app.services.repositories.dissolution_repository import DissolutionRepository
from app.services.repositories.headquarters_change_repository import HeadquartersChangeRepository
from app.services.repositories.legal_representative_change_repository import LegalRepresentativeChangeRepository
from app.services.repositories.member_shareholder_change_repository import MemberShareholderChangeRepository
from app.services.repositories.resumption_repository import ResumptionRepository
from app.services.repositories.temporary_suspension_repository import TemporarySuspensionRepository
from app.core.transaction_manager import transaction
from app.core.audit_logger import audit_logger
from app.core.permissions.matrix import Role, Action


class ProcedureServiceError(Exception):
    """
    Business logic error for procedure operations.
    Lỗi logic nghiệp vụ cho các hoạt động thủ tục.
    """
    def __init__(self, message: str, code: str, errors: Optional[List[ValidationError]] = None):
        self.message = message
        self.code = code
        self.errors = errors or []
        super().__init__(self.message)


class ProcedureService:
    """
    Procedure service for business licensing operations.
    Dịch vụ thủ tục cho các hoạt động cấp phép kinh doanh.

    Orchestrates business logic, validation, and state transitions.
    Điều phối logic nghiệp vụ, xác thực và chuyển đổi trạng thái.
    """

    # Map procedure codes to repository classes
    PROCEDURE_REPOSITORY_MAP = {
        "CAPITAL_CHANGE": CapitalChangeRepository,
        "CHANGE_BUSINESS_LINES": ChangeBusinessLinesRepository,
        "DISSOLUTION": DissolutionRepository,
        "HEADQUARTERS_CHANGE": HeadquartersChangeRepository,
        "LEGAL_REPRESENTATIVE_CHANGE": LegalRepresentativeChangeRepository,
        "MEMBER_SHAREHOLDER_CHANGE": MemberShareholderChangeRepository,
        "RESUMPTION": ResumptionRepository,
        "TEMPORARY_SUSPENSION": TemporarySuspensionRepository,
        "REGISTRATION": CapitalChangeRepository,
        "AMENDMENT": CapitalChangeRepository,
        "TERMINATION": DissolutionRepository,
        "AUTHORIZATION": CapitalChangeRepository,
    }

    # Map procedure codes to model classes
    PROCEDURE_MODEL_MAP = {
        "CAPITAL_CHANGE": CapitalChange,
        "CHANGE_BUSINESS_LINES": ChangeBusinessLines,
        "DISSOLUTION": Dissolution,
        "HEADQUARTERS_CHANGE": HeadquartersChange,
        "LEGAL_REPRESENTATIVE_CHANGE": LegalRepresentativeChange,
        "MEMBER_SHAREHOLDER_CHANGE": MemberShareholderChange,
        "RESUMPTION": Resumption,
        "TEMPORARY_SUSPENSION": TemporarySuspension,
        "REGISTRATION": CapitalChange,
        "AMENDMENT": CapitalChange,
        "TERMINATION": Dissolution,
        "AUTHORIZATION": CapitalChange,
    }

    def __init__(self, db: Session):
        """
        Initialize procedure service.
        Khởi tạo dịch vụ thủ tục.

        Args:
            db: Database session / Phiên cơ sở dữ liệu
        """
        self.db = db
        self.state_machine = StateMachineService()
        self.validation = ValidationService(self.state_machine)

    def _get_repository(self, procedure_code: str):
        """
        Get repository instance for procedure code.
        Lấy instance repository cho mã thủ tục.

        Args:
            procedure_code: Procedure code / Mã thủ tục

        Returns:
            Repository instance / Instance repository
        """
        repository_class = self.PROCEDURE_REPOSITORY_MAP.get(procedure_code)
        if not repository_class:
            raise ProcedureServiceError(
                message=f"Unknown procedure code: {procedure_code}",
                code="UNKNOWN_PROCEDURE_CODE"
            )
        return repository_class(self.db)

    def _get_model_class(self, procedure_code: str):
        """
        Get model class for procedure code.
        Lấy class model cho mã thủ tục.

        Args:
            procedure_code: Procedure code / Mã thủ tục

        Returns:
            Model class / Class model
        """
        model_class = self.PROCEDURE_MODEL_MAP.get(procedure_code)
        if not model_class:
            raise ProcedureServiceError(
                message=f"Unknown procedure code: {procedure_code}",
                code="UNKNOWN_PROCEDURE_CODE"
            )
        return model_class

    def create_procedure(
        self,
        procedure_code: str,
        request_id: UUID,
        payload: Dict[str, Any],
        actor: ActorType = ActorType.AI,
        role: Role = Role.USER
    ) -> Any:
        """
        Create new procedure with validation and audit logging.
        Tạo thủ tục mới với xác thực và ghi âm kiểm toán.

        PHASE 12: Wrapped in explicit transaction with audit logging.
        PHASE 12: Bọc trong giao dịch rõ ràng với ghi âm kiểm toán.

        Args:
            procedure_code: Procedure type code / Mã loại thủ tục
            request_id: Unique request identifier / Định danh yêu cầu duy nhất
            payload: Business data payload / Dữ liệu nghiệp vụ
            actor: Actor creating procedure / Tác nhân tạo thủ tục
            role: Role of actor for audit logging / Vai trò của tác nhân để ghi âm

        Returns:
            Created procedure instance / Instance thủ tục đã tạo

        Raises:
            ProcedureServiceError: If validation fails / Nếu xác thực thất bại
        """
        # Prepare data for validation
        data = {
            "request_id": request_id,
            "procedure_code": procedure_code,
            "payload": payload
        }

        # Validate procedure data
        validation_errors = self.validation.validate_procedure_data(data)
        if not self.validation.is_valid(validation_errors):
            audit_logger.log_validation_failed(
                actor=actor,
                role=role,
                action=Action.CREATE,
                procedure_code=procedure_code,
                errors=validation_errors
            )
            raise ProcedureServiceError(
                message="Procedure validation failed",
                code="VALIDATION_FAILED",
                errors=validation_errors
            )

        # Get initial status
        initial_status = self.state_machine.get_initial_status()

        # Create procedure instance
        model_class = self._get_model_class(procedure_code)
        repository = self._get_repository(procedure_code)

        now = datetime.now(timezone.utc)
        procedure = model_class(
            id=uuid4(),
            request_id=request_id,
            procedure_code=procedure_code,
            status=initial_status,
            payload=payload,
            created_at=now,
            updated_at=now
        )

        # PHASE 12: Explicit transaction boundary for atomicity
        # PHASE 12: Ranh giới giao dịch rõ ràng để đảm bảo tính nguyên tử
        with transaction(self.db):
            # Persist to database
            created_procedure = repository.create(procedure)

            # PHASE 12: Audit logging after successful creation
            # PHASE 12: Ghi âm kiểm toán sau khi tạo thành công
            audit_logger.log_procedure_created(
                actor=actor,
                role=role,
                procedure_id=created_procedure.id,
                procedure_code=procedure_code,
                request_id=request_id
            )

        return created_procedure

    def update_procedure(
        self,
        procedure_code: str,
        procedure_id: UUID,
        payload: Dict[str, Any],
        actor: ActorType = ActorType.AI,
        role: Role = Role.USER
    ) -> Any:
        """
        Update existing procedure data with transaction and audit logging.
        Cập nhật dữ liệu thủ tục hiện có với giao dịch và ghi âm kiểm toán.

        PHASE 12: Wrapped in explicit transaction with audit logging.
        PHASE 12: Bọc trong giao dịch rõ ràng với ghi âm kiểm toán.

        Args:
            procedure_code: Procedure type code / Mã loại thủ tục
            procedure_id: Procedure identifier / Định danh thủ tục
            payload: Updated business data / Dữ liệu nghiệp vụ cập nhật
            actor: Actor updating procedure / Tác nhân cập nhật thủ tục
            role: Role of actor for audit logging / Vai trò của tác nhân để ghi âm

        Returns:
            Updated procedure instance / Instance thủ tục đã cập nhật

        Raises:
            ProcedureServiceError: If procedure not found or update fails
        """
        repository = self._get_repository(procedure_code)

        # Retrieve existing procedure
        procedure = repository.get_by_id(procedure_id)
        if not procedure:
            raise ProcedureServiceError(
                message=f"Procedure not found: {procedure_id}",
                code="PROCEDURE_NOT_FOUND"
            )

        # Update payload and timestamp
        now = datetime.utcnow()
        update_data = {
            "payload": payload,
            "updated_at": now
        }

        # PHASE 12: Explicit transaction boundary for atomicity
        # PHASE 12: Ranh giới giao dịch rõ ràng để đảm bảo tính nguyên tử
        with transaction(self.db):
            updated_procedure = repository.update(procedure_id, update_data)

            # PHASE 12: Audit logging after successful update
            # PHASE 12: Ghi âm kiểm toán sau khi cập nhật thành công
            audit_logger.log_procedure_updated(
                actor=actor,
                role=role,
                procedure_id=procedure_id,
                procedure_code=procedure_code,
                request_id=procedure.request_id
            )

        return updated_procedure

    def change_procedure_status(
        self,
        procedure_code: str,
        procedure_id: UUID,
        new_status: str,
        actor: ActorType = ActorType.AI,
        role: Role = Role.USER
    ) -> Any:
        """
        Change procedure status with state machine validation and audit logging.
        Thay đổi trạng thái thủ tục với xác thực máy trạng thái và ghi âm kiểm toán.

        PHASE 12: Wrapped in explicit transaction with comprehensive audit logging.
        PHASE 12: Bọc trong giao dịch rõ ràng với ghi âm kiểm toán toàn diện.

        Args:
            procedure_code: Procedure type code / Mã loại thủ tục
            procedure_id: Procedure identifier / Định danh thủ tục
            new_status: Target status / Trạng thái đích
            actor: Actor performing transition / Tác nhân thực hiện chuyển đổi
            role: Role of actor for audit logging / Vai trò của tác nhân để ghi âm

        Returns:
            Updated procedure instance / Instance thủ tục đã cập nhật

        Raises:
            ProcedureServiceError: If transition is invalid / Nếu chuyển đổi không hợp lệ
        """
        repository = self._get_repository(procedure_code)

        # Retrieve existing procedure
        procedure = repository.get_by_id(procedure_id)
        if not procedure:
            raise ProcedureServiceError(
                message=f"Procedure not found: {procedure_id}",
                code="PROCEDURE_NOT_FOUND"
            )

        current_status = procedure.status

        # Validate transition
        transition_errors = self.validation.validate_transition_allowed(
            current_status, new_status, actor
        )
        if not self.validation.is_valid(transition_errors):
            audit_logger.log_validation_failed(
                actor=actor,
                role=role,
                action=self._map_status_to_action(new_status),
                procedure_code=procedure_code,
                errors=transition_errors
            )
            raise ProcedureServiceError(
                message="Status transition not allowed",
                code="INVALID_TRANSITION",
                errors=transition_errors
            )

        # Update status
        # PHASE 12: Wrapped in explicit transaction() context manager for atomic boundaries.
        # Ensures that state change and audit log are committed together or rolled back together.
        # PHASE 12: Bọc trong context manager transaction() rõ ràng để ranh giới nguyên tử.
        # Đảm bảo rằng thay đổi trạng thái và nhật ký kiểm toán được cam kết cùng nhau hoặc rollback cùng nhau.
        now = datetime.utcnow()
        update_data = {
            "status": new_status,
            "updated_at": now
        }

        with transaction(self.db):
            updated_procedure = repository.update(procedure_id, update_data)

            # PHASE 12: Audit logging for compliance (REQUIRED FOR GOVERNMENT SYSTEMS)
            # Records: actor, role, old_status, new_status, timestamp
            # PHASE 12: Ghi âm kiểm toán để tuân thủ (BẮT BUỘC ĐỐI VỚI HỆ THỐNG CHÍNH PHỦ)
            # Ghi âm: tác nhân, vai trò, trạng thái cũ, trạng thái mới, dấu thời gian
            audit_logger.log_status_changed(
                actor=actor,
                role=role,
                procedure_id=procedure_id,
                procedure_code=procedure_code,
                state_before=current_status,
                state_after=new_status
            )

        return updated_procedure

    @staticmethod
    def _map_status_to_action(new_status: str) -> Action:
        """
        Map status to corresponding action for audit logging.
        Ánh xạ trạng thái thành hành động tương ứng để ghi âm kiểm toán.

        Args:
            new_status: New status / Trạng thái mới

        Returns:
            Corresponding action / Hành động tương ứng
        """
        if new_status == "PENDING_REVIEW":
            return Action.SUBMIT
        elif new_status == "ESCALATED":
            return Action.ESCALATE
        elif new_status == "APPROVED":
            return Action.APPROVE
        elif new_status == "REJECTED":
            return Action.REJECT
        elif new_status in ["SUBMITTED_TO_BRO"]:
            return Action.REVIEW
        else:
            return Action.UPDATE

    def get_procedure_by_id(self, procedure_code: str, procedure_id: UUID) -> Optional[Any]:
        """
        Retrieve procedure by ID.
        Truy xuất thủ tục theo ID.

        Args:
            procedure_code: Procedure type code / Mã loại thủ tục
            procedure_id: Procedure identifier / Định danh thủ tục

        Returns:
            Procedure instance or None / Instance thủ tục hoặc None
        """
        repository = self._get_repository(procedure_code)
        return repository.get_by_id(procedure_id)

    def get_procedure_by_request_id(self, procedure_code: str, request_id: UUID) -> Optional[Any]:
        """
        Retrieve procedure by request ID.
        Truy xuất thủ tục theo request ID.

        Args:
            procedure_code: Procedure type code / Mã loại thủ tục
            request_id: Request identifier / Định danh yêu cầu

        Returns:
            Procedure instance or None / Instance thủ tục hoặc None
        """
        repository = self._get_repository(procedure_code)
        return repository.get_by_request_id(request_id)

    def list_procedures_by_code(self, procedure_code: str) -> List[Any]:
        """
        List all procedures of specific type.
        Liệt kê tất cả các thủ tục của loại cụ thể.

        Args:
            procedure_code: Procedure type code / Mã loại thủ tục

        Returns:
            List of procedure instances / Danh sách các instance thủ tục
        """
        repository = self._get_repository(procedure_code)
        return repository.list_by_procedure_code(procedure_code)

    def list_procedures(self, procedure_code: Optional[str] = None) -> List[Any]:
        """
        List procedures across all types or filter by code.
        Liệt kê thủ tục theo tất cả loại hoặc lọc theo mã.

        Args:
            procedure_code: Optional procedure code / Mã thủ tục tùy chọn

        Returns:
            List of procedure instances / Danh sách các instance thủ tục
        """
        if procedure_code:
            return self.list_procedures_by_code(procedure_code)

        procedures: List[Any] = []
        inspector = inspect(self.db.get_bind())
        table_names = set(inspector.get_table_names())

        for code in self.PROCEDURE_REPOSITORY_MAP.keys():
            try:
                model_class = self._get_model_class(code)
                table_name = getattr(model_class, "__tablename__", "")
                if table_name and table_name not in table_names:
                    continue
                repository = self._get_repository(code)
                procedures.extend(repository.list_by_procedure_code(code))
            except Exception:
                self.db.rollback()
                import logging

                logging.getLogger(__name__).warning(
                    "list_procedures skipped code due to repository error",
                    extra={"procedure_code": code},
                    exc_info=True,
                )

        def sort_key(item: Any) -> datetime:
            created_at = getattr(item, "created_at", None)
            if isinstance(created_at, datetime):
                return created_at
            return datetime.min.replace(tzinfo=timezone.utc)

        procedures.sort(key=sort_key, reverse=True)
        return procedures

    def get_procedure_statistics(self) -> Dict[str, Any]:
        """
        Get aggregate statistics for procedures.
        Lấy thống kê tổng hợp cho thủ tục.

        Returns:
            Dictionary with statistics / Từ điển với thống kê
        """
        from sqlalchemy import func
        from datetime import timedelta

        stats = {
            "total": 0,
            "by_status": {},
            "by_code": {},
            "recent_count_7d": 0
        }

        # Count by procedure type (code)
        procedure_types = [
            ("CAPITAL_CHANGE", CapitalChangeRepository),
            ("CHANGE_BUSINESS_LINES", ChangeBusinessLinesRepository),
            ("DISSOLUTION", DissolutionRepository),
            ("HEADQUARTERS_CHANGE", HeadquartersChangeRepository),
            ("LEGAL_REPRESENTATIVE_CHANGE", LegalRepresentativeChangeRepository),
            ("MEMBER_SHAREHOLDER_CHANGE", MemberShareholderChangeRepository),
            ("RESUMPTION", ResumptionRepository),
            ("TEMPORARY_SUSPENSION", TemporarySuspensionRepository),
        ]

        total_count = 0
        now = datetime.now(timezone.utc)
        recent_cutoff = now - timedelta(days=7)

        for code, repo_class in procedure_types:
            repo = repo_class(self.db)
            procedures = repo.list_by_procedure_code(code)
            count = len(procedures)
            total_count += count
            stats["by_code"][code] = count

            # Count recent
            recent = sum(1 for p in procedures if p.created_at and p.created_at >= recent_cutoff)
            stats["recent_count_7d"] += recent

            # Count by status
            for p in procedures:
                status_key = p.status if hasattr(p, 'status') else "UNKNOWN"
                stats["by_status"][status_key] = stats["by_status"].get(status_key, 0) + 1

        stats["total"] = total_count
        return stats
