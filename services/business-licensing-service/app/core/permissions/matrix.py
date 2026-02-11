# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/core/permissions/matrix.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): enum, typing, app.services.state_machine_service
# Imports (VI): enum, typing, app.services.state_machine_service
# Functions (EN): is_action_allowed
# Functions (VI): is_action_allowed
# Classes (EN): Role, Action
# Classes (VI): Role, Action
# Variables (EN): ROLE_ACTOR_MAP, STATELESS_PERMISSIONS, STATE_PERMISSIONS
# Variables (VI): ROLE_ACTOR_MAP, STATELESS_PERMISSIONS, STATE_PERMISSIONS
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
Permission Matrix
Ma trận phân quyền

Declarative permission rules per role and procedure state.
Quy tắc phân quyền khai báo theo vai trò và trạng thái thủ tục.
"""

from enum import Enum
from typing import Dict, Set, Optional

from app.services.state_machine_service import ProcedureStatus
from app.services.state_machine_service import ActorType


class Role(str, Enum):
    """
    System roles.
    Các vai trò hệ thống.
    """
    USER = "USER"
    OFFICER = "OFFICER"
    REVIEWER = "REVIEWER"
    ADMIN = "ADMIN"
    SYSTEM = "SYSTEM"


class Action(str, Enum):
    """
    Allowed actions at API boundary.
    Các hành động được phép tại biên API.
    """
    CREATE = "create"
    READ = "read"
    UPDATE = "update"
    SUBMIT = "submit"
    REVIEW = "review"
    APPROVE = "approve"
    REJECT = "reject"
    ESCALATE = "escalate"


ROLE_ACTOR_MAP: Dict[Role, ActorType] = {
    Role.USER: ActorType.HUMAN,
    Role.OFFICER: ActorType.HUMAN,
    Role.REVIEWER: ActorType.HUMAN,
    Role.ADMIN: ActorType.HUMAN,
    Role.SYSTEM: ActorType.SYSTEM,
}

# Stateless actions (no existing status yet)
STATELESS_PERMISSIONS: Dict[Action, Set[Role]] = {
    Action.CREATE: {Role.USER, Role.OFFICER, Role.REVIEWER, Role.ADMIN, Role.SYSTEM},
    Action.READ: {Role.USER, Role.OFFICER, Role.REVIEWER, Role.ADMIN, Role.SYSTEM},
}

# Stateful permissions per status
STATE_PERMISSIONS: Dict[ProcedureStatus, Dict[Action, Set[Role]]] = {
    ProcedureStatus.DRAFT: {
        Action.UPDATE: {Role.USER, Role.OFFICER, Role.ADMIN, Role.SYSTEM},
        Action.SUBMIT: {Role.USER, Role.OFFICER, Role.ADMIN, Role.SYSTEM},
    },
    ProcedureStatus.PENDING_REVIEW: {
        Action.READ: {Role.USER, Role.OFFICER, Role.REVIEWER, Role.ADMIN},
        Action.REVIEW: {Role.OFFICER, Role.REVIEWER, Role.ADMIN},
        Action.ESCALATE: {Role.OFFICER, Role.REVIEWER, Role.ADMIN},
        Action.APPROVE: {Role.REVIEWER, Role.ADMIN},
        Action.REJECT: {Role.REVIEWER, Role.ADMIN},
    },
    ProcedureStatus.ESCALATED: {
        Action.REVIEW: {Role.ADMIN},
        Action.APPROVE: {Role.ADMIN},
        Action.REJECT: {Role.ADMIN},
        Action.UPDATE: {Role.ADMIN},
    },
    ProcedureStatus.SUBMITTED_TO_BRO: {
        Action.APPROVE: {Role.SYSTEM},
        Action.REJECT: {Role.SYSTEM},
    },
    ProcedureStatus.APPROVED: {},
    ProcedureStatus.REJECTED: {
        Action.UPDATE: {Role.ADMIN, Role.OFFICER},
        Action.SUBMIT: {Role.ADMIN, Role.OFFICER},
    },
}


def is_action_allowed(role: Role, action: Action, status: Optional[ProcedureStatus]) -> bool:
    """
    Check if role can perform action in given status.
    Kiểm tra vai trò có thể thực hiện hành động ở trạng thái đã cho không.
    """
    if status is None:
        allowed_roles = STATELESS_PERMISSIONS.get(action, set())
        return role in allowed_roles

    state_actions = STATE_PERMISSIONS.get(status, {})
    allowed_roles = state_actions.get(action, set())
    return role in allowed_roles