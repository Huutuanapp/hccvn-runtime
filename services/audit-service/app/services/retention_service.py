# ============================================
# File: hccvn-runtime/services/audit-service/app/services/retention_service.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): datetime, sqlalchemy.orm, app.core.config, app.models.audit_model
# Imports (VI): datetime, sqlalchemy.orm, app.core.config, app.models.audit_model
# Functions (EN): cleanup_expired_audits
# Functions (VI): cleanup_expired_audits
# Classes (EN): none
# Classes (VI): none
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/audit-service/app/services/retention_service.py

EN:
Retention policy for audit records.
Deletes records older than configured threshold.

VI:
Chính sách lưu trữ audit.
Xóa các bản ghi audit quá hạn theo cấu hình.
"""

from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.audit_model import AuditRecord


def cleanup_expired_audits(db: Session) -> int:
    """
    EN:
    Delete audit records older than retention period.

    VI:
    Xóa audit cũ hơn thời gian retention cho phép.
    """

    if not settings.ENABLE_RETENTION_CLEANUP:
        return 0

    threshold = datetime.utcnow() - timedelta(days=settings.AUDIT_RETENTION_DAYS)

    deleted = (
        db.query(AuditRecord)
        .filter(AuditRecord.created_at < threshold)
        .delete(synchronize_session=False)
    )

    db.commit()
    return deleted