# ============================================
# File: hccvn-runtime/services/user-service/app/services/audit_trail.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): datetime, typing, uuid, sqlalchemy.orm, app.models.user_behavior
# Imports (VI): datetime, typing, uuid, sqlalchemy.orm, app.models.user_behavior
# Functions (EN): log_user_action
# Functions (VI): log_user_action
# Classes (EN): none
# Classes (VI): none
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# =========================================================
# File Path: services/user-service/app/services/audit_trail.py
# =========================================================
"""
EN:
- Append-only audit logging helper.
- NO query, NO state, NO business logic.

VI:
- Ghi audit bất biến (chỉ ghi thêm).
- Không truy vấn, không giữ trạng thái.
"""

from datetime import datetime
from typing import Optional, Dict, Any
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.user_behavior import UserBehavior


def log_user_action(
    *,
    db: Session,
    user_id: UUID,
    action_type: str,
    source: str,
    metadata: Optional[Dict[str, Any]] = None,
) -> None:
    """
    EN:
    Append immutable user action record.

    VI:
    Ghi hành động người dùng theo kiểu append-only.
    """
    behavior = UserBehavior(
        user_id=user_id,
        action_type=action_type,
        source=source,
        metadata=metadata or {},
        created_at=datetime.utcnow(),
    )
    db.add(behavior)
    db.commit()