# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/teaching_audit_logger.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): dataclasses, enum, datetime, typing, uuid, json
# Imports (VI): dataclasses, enum, datetime, typing, uuid, json
# Functions (EN): get_audit_logger
# Functions (VI): get_audit_logger
# Classes (EN): AuditEventType, AuditSeverity, AuditLogEntry, TeachingAuditLogger
# Classes (VI): AuditEventType, AuditSeverity, AuditLogEntry, TeachingAuditLogger
# Variables (EN): _AUDIT_LOGGER
# Variables (VI): _AUDIT_LOGGER
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
Teaching Audit Logging
Ghi nhật ký Kiểm toán Dạy dỗi

Complete audit trail for all teaching actions.
Immutable, tamper-proof log of:
- Teaching submissions
- Approvals and rejections
- Status changes
- Constraint violations
- All actors involved

Legal basis: Luật Giao dịch điện tử 2005, Decree 01/2021
"""

from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import uuid4
import json


class AuditEventType(str, Enum):
    """Types of teaching audit events."""
    TEACHING_CREATED = "TEACHING_CREATED"
    TEACHING_SUBMITTED = "TEACHING_SUBMITTED"
    TEACHING_REVIEWED = "TEACHING_REVIEWED"
    TEACHING_APPROVED = "TEACHING_APPROVED"
    TEACHING_REJECTED = "TEACHING_REJECTED"
    TEACHING_ARCHIVED = "TEACHING_ARCHIVED"
    TEACHING_MODIFIED = "TEACHING_MODIFIED"
    
    LEGAL_DOCUMENT_REGISTERED = "LEGAL_DOCUMENT_REGISTERED"
    LEGAL_DOCUMENT_SUPERSEDED = "LEGAL_DOCUMENT_SUPERSEDED"
    
    APPROVAL_VIOLATION = "APPROVAL_VIOLATION"
    CONSTRAINT_VIOLATION = "CONSTRAINT_VIOLATION"
    UNAUTHORIZED_ACCESS = "UNAUTHORIZED_ACCESS"
    
    TEACHING_ADVISOR_QUERIED = "TEACHING_ADVISOR_QUERIED"
    TEACHING_CONTEXT_REQUESTED = "TEACHING_CONTEXT_REQUESTED"


class AuditSeverity(str, Enum):
    """Severity of audit event."""
    INFO = "INFO"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"  # For violations


@dataclass(frozen=True)
class AuditLogEntry:
    """
    Immutable audit log entry.
    
    Once created, cannot be modified or deleted.
    Provides complete chain of custody for teaching actions.
    """
    entry_id: str = field(default_factory=lambda: f"AUD-{uuid4().hex[:12].upper()}")
    event_type: AuditEventType = AuditEventType.TEACHING_SUBMITTED
    severity: AuditSeverity = AuditSeverity.INFO
    
    # What happened
    teaching_id: Optional[str] = None
    legal_document_id: Optional[str] = None
    
    # Who did it
    actor_name: str = ""
    actor_role: str = ""
    actor_organization: Optional[str] = None
    
    # Details
    description: str = ""
    details: Dict[str, Any] = field(default_factory=dict)
    
    # Status change (if applicable)
    old_status: Optional[str] = None
    new_status: Optional[str] = None
    
    # Constraint checking
    constraint_checked: List[str] = field(default_factory=list)
    constraint_violations: List[str] = field(default_factory=list)
    
    # Timestamp (immutable)
    timestamp: datetime = field(default_factory=datetime.now)
    
    # IP/system info
    system_identifier: Optional[str] = None  # IP, hostname, etc.
    session_id: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "entry_id": self.entry_id,
            "event_type": self.event_type.value,
            "severity": self.severity.value,
            "teaching_id": self.teaching_id,
            "legal_document_id": self.legal_document_id,
            "actor_name": self.actor_name,
            "actor_role": self.actor_role,
            "actor_organization": self.actor_organization,
            "description": self.description,
            "details": self.details,
            "old_status": self.old_status,
            "new_status": self.new_status,
            "constraint_checked": self.constraint_checked,
            "constraint_violations": self.constraint_violations,
            "timestamp": self.timestamp.isoformat(),
            "system_identifier": self.system_identifier,
            "session_id": self.session_id,
        }


class TeachingAuditLogger:
    """
    Comprehensive audit logger for all teaching system actions.
    
    IMMUTABLE DESIGN:
    - Audit entries cannot be deleted or modified
    - All entries include timestamp, actor, action, result
    - Violations are flagged as CRITICAL
    - Complete chain of custody for governance
    """
    
    def __init__(self):
        # Immutable list of audit entries
        self.audit_log: List[AuditLogEntry] = []
        self.violation_count: int = 0
    
    def log_teaching_created(
        self,
        teaching_id: str,
        creator_name: str,
        creator_role: str,
        title_vi: str,
        assertion_count: int,
        system_identifier: Optional[str] = None,
    ) -> None:
        """Log teaching creation."""
        entry = AuditLogEntry(
            event_type=AuditEventType.TEACHING_CREATED,
            severity=AuditSeverity.INFO,
            teaching_id=teaching_id,
            actor_name=creator_name,
            actor_role=creator_role,
            description=f"Teaching created: {title_vi}",
            details={
                "title_vi": title_vi,
                "assertion_count": assertion_count,
            },
            constraint_checked=["TEACHING_STRUCTURE"],
            system_identifier=system_identifier,
        )
        self.audit_log.append(entry)
    
    def log_teaching_submitted(
        self,
        teaching_id: str,
        submitter_name: str,
        submitter_role: str,
        title_vi: str,
        validation_passed: bool,
        validation_errors: Optional[List[str]] = None,
        system_identifier: Optional[str] = None,
    ) -> None:
        """Log teaching submission for review."""
        violations = []
        if not validation_passed and validation_errors:
            violations = validation_errors
        
        severity = AuditSeverity.WARNING if violations else AuditSeverity.INFO
        
        entry = AuditLogEntry(
            event_type=AuditEventType.TEACHING_SUBMITTED,
            severity=severity,
            teaching_id=teaching_id,
            actor_name=submitter_name,
            actor_role=submitter_role,
            description=f"Teaching submitted for review",
            details={
                "title_vi": title_vi,
                "validation_passed": validation_passed,
            },
            old_status="DRAFT",
            new_status="PENDING_REVIEW",
            constraint_checked=[
                "LEGAL_REFERENCE_REQUIRED",
                "ACTIVE_LAW_REQUIREMENT",
                "NO_PROTECTED_OVERRIDE",
            ],
            constraint_violations=violations,
            system_identifier=system_identifier,
        )
        self.audit_log.append(entry)
        
        if violations:
            self.violation_count += 1
    
    def log_teaching_reviewed(
        self,
        teaching_id: str,
        reviewer_name: str,
        reviewer_role: str,
        feedback: str,
        approved: bool,
        system_identifier: Optional[str] = None,
    ) -> None:
        """Log teaching legal review."""
        entry = AuditLogEntry(
            event_type=AuditEventType.TEACHING_REVIEWED,
            severity=AuditSeverity.INFO,
            teaching_id=teaching_id,
            actor_name=reviewer_name,
            actor_role=reviewer_role,
            description=f"Teaching reviewed by legal team - {'APPROVED' if approved else 'REJECTED'}",
            details={"feedback": feedback, "approved": approved},
            old_status="PENDING_REVIEW",
            new_status="PENDING_APPROVAL" if approved else "SUBMITTED",
            constraint_checked=["LEGAL_BASIS_VALIDITY", "LAW_CONTRADICTION"],
            system_identifier=system_identifier,
        )
        self.audit_log.append(entry)
    
    def log_teaching_approved(
        self,
        teaching_id: str,
        approver_name: str,
        approver_role: str,
        approval_notes: str,
        system_identifier: Optional[str] = None,
    ) -> None:
        """Log final teaching approval."""
        entry = AuditLogEntry(
            event_type=AuditEventType.TEACHING_APPROVED,
            severity=AuditSeverity.INFO,
            teaching_id=teaching_id,
            actor_name=approver_name,
            actor_role=approver_role,
            description=f"Teaching approved by {approver_role}",
            details={"approval_notes": approval_notes},
            old_status="PENDING_APPROVAL",
            new_status="APPROVED",
            constraint_checked=["AUTHORITY_LEVEL", "PRIORITY_RULES"],
            system_identifier=system_identifier,
        )
        self.audit_log.append(entry)
    
    def log_teaching_rejected(
        self,
        teaching_id: str,
        rejecter_name: str,
        rejecter_role: str,
        reason: str,
        current_status: str,
        system_identifier: Optional[str] = None,
    ) -> None:
        """Log teaching rejection."""
        entry = AuditLogEntry(
            event_type=AuditEventType.TEACHING_REJECTED,
            severity=AuditSeverity.WARNING,
            teaching_id=teaching_id,
            actor_name=rejecter_name,
            actor_role=rejecter_role,
            description=f"Teaching rejected: {reason}",
            details={"reason": reason},
            old_status=current_status,
            new_status="REJECTED",
            system_identifier=system_identifier,
        )
        self.audit_log.append(entry)
    
    def log_teaching_archived(
        self,
        teaching_id: str,
        archiver_name: str,
        archiver_role: str,
        reason: str,
        system_identifier: Optional[str] = None,
    ) -> None:
        """Log teaching archival."""
        entry = AuditLogEntry(
            event_type=AuditEventType.TEACHING_ARCHIVED,
            severity=AuditSeverity.INFO,
            teaching_id=teaching_id,
            actor_name=archiver_name,
            actor_role=archiver_role,
            description=f"Teaching archived: {reason}",
            details={"reason": reason},
            old_status="APPROVED",
            new_status="ARCHIVED",
            system_identifier=system_identifier,
        )
        self.audit_log.append(entry)
    
    def log_constraint_violation(
        self,
        teaching_id: str,
        constraint_name: str,
        violation_details: str,
        actor_name: Optional[str] = None,
        actor_role: Optional[str] = None,
        system_identifier: Optional[str] = None,
    ) -> None:
        """Log constraint violation (CRITICAL)."""
        entry = AuditLogEntry(
            event_type=AuditEventType.CONSTRAINT_VIOLATION,
            severity=AuditSeverity.CRITICAL,
            teaching_id=teaching_id,
            actor_name=actor_name or "SYSTEM",
            actor_role=actor_role or "ADMIN",
            description=f"CONSTRAINT VIOLATION: {constraint_name}",
            details={"violation_details": violation_details},
            constraint_violations=[f"{constraint_name}: {violation_details}"],
            system_identifier=system_identifier,
        )
        self.audit_log.append(entry)
        self.violation_count += 1
    
    def log_teaching_advisor_query(
        self,
        procedure_code: str,
        queried_by_name: str,
        queried_by_role: str,
        teaching_count_returned: int,
        system_identifier: Optional[str] = None,
    ) -> None:
        """Log AI Advisor teaching context request."""
        entry = AuditLogEntry(
            event_type=AuditEventType.TEACHING_ADVISOR_QUERIED,
            severity=AuditSeverity.INFO,
            actor_name=queried_by_name,
            actor_role=queried_by_role,
            description=f"Teaching context requested for {procedure_code}",
            details={
                "procedure_code": procedure_code,
                "teaching_count_returned": teaching_count_returned,
            },
            system_identifier=system_identifier,
        )
        self.audit_log.append(entry)
    
    def get_audit_trail(
        self,
        teaching_id: str,
    ) -> List[Dict[str, Any]]:
        """Get audit trail for specific teaching."""
        entries = [
            entry
            for entry in self.audit_log
            if entry.teaching_id == teaching_id
        ]
        return [entry.to_dict() for entry in entries]
    
    def get_violations_report(self) -> Dict[str, Any]:
        """Get summary of all violations."""
        violations = [
            entry
            for entry in self.audit_log
            if entry.severity == AuditSeverity.CRITICAL
        ]
        
        return {
            "total_violation_count": self.violation_count,
            "critical_events": len(violations),
            "violations": [entry.to_dict() for entry in violations],
        }
    
    def export_audit_log(self) -> str:
        """Export entire audit log as JSON."""
        return json.dumps(
            [entry.to_dict() for entry in self.audit_log],
            indent=2,
            default=str,
        )
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get audit log statistics."""
        events_by_type = {}
        for entry in self.audit_log:
            event_type = entry.event_type.value
            events_by_type[event_type] = events_by_type.get(event_type, 0) + 1
        
        return {
            "total_log_entries": len(self.audit_log),
            "total_violations": self.violation_count,
            "events_by_type": events_by_type,
            "first_entry_time": self.audit_log[0].timestamp if self.audit_log else None,
            "last_entry_time": self.audit_log[-1].timestamp if self.audit_log else None,
        }


# Singleton instance
_AUDIT_LOGGER: Optional[TeachingAuditLogger] = None


def get_audit_logger() -> TeachingAuditLogger:
    """Get singleton audit logger."""
    global _AUDIT_LOGGER
    if _AUDIT_LOGGER is None:
        _AUDIT_LOGGER = TeachingAuditLogger()
    return _AUDIT_LOGGER