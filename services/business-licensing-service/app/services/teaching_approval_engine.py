# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/teaching_approval_engine.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): dataclasses, enum, datetime, typing, uuid, app.models.legal_governance
# Imports (VI): dataclasses, enum, datetime, typing, uuid, app.models.legal_governance
# Functions (EN): get_approval_engine
# Functions (VI): get_approval_engine
# Classes (EN): ApprovalViolation, ApprovalRule, TeachingApprovalEngine, ApprovalRecord, ViolationRecord
# Classes (VI): ApprovalViolation, ApprovalRule, TeachingApprovalEngine, ApprovalRecord, ViolationRecord
# Variables (EN): _APPROVAL_ENGINE
# Variables (VI): _APPROVAL_ENGINE
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
Teaching Approval Engine
Công cụ Phê duyệt Dạy dỗi

CRITICAL: Enforces strict approval workflow for all teachings.
No teaching can bypass human approval or violate legal constraints.

Priority Order (IMMUTABLE):
1. Law > Cannot be taught away
2. Rule Engine > Cannot be overridden by teachings
3. User Teaching > Requires approval, audit, governance
4. AI Advisor > Can only use approved teachings

Legal basis: Luật Doanh nghiệp 2020, Luật Giao dịch điện tử 2005
"""

from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Tuple
from uuid import uuid4

from app.models.legal_governance import (
    UserTeaching,
    TeachingStatus,
    TeachingAssertion,
    TeachingApprovalPolicy,
    TeachingPriority,
    LegalReference,
    get_teaching,
    get_legal_document,
)


class ApprovalViolation(Exception):
    """Raised when teaching violates approval rules."""
    pass


@dataclass
class ApprovalRule:
    """Single approval rule that cannot be violated."""
    rule_id: str
    description: str
    applies_to_status: List[TeachingStatus]
    enforces: str  # "LEGAL_BASIS", "SCOPE", "PRIORITY", "TIMELINE", "AUTHORITY"


class TeachingApprovalEngine:
    """
    Strict enforcement engine for teaching approval workflow.
    
    Rules:
    1. No teaching without legal reference
    2. No teaching that contradicts active law
    3. No teaching without legal review
    4. No teaching without appropriate authority approval
    5. All teaching transitions are audited
    """
    
    RULES = [
        ApprovalRule(
            rule_id="RULE_1",
            description="All teachings must cite active legal reference",
            applies_to_status=[TeachingStatus.SUBMITTED],
            enforces="LEGAL_BASIS",
        ),
        ApprovalRule(
            rule_id="RULE_2",
            description="Teaching cannot contradict active laws",
            applies_to_status=[TeachingStatus.SUBMITTED, TeachingStatus.PENDING_REVIEW],
            enforces="LEGAL_BASIS",
        ),
        ApprovalRule(
            rule_id="RULE_3",
            description="CRITICAL teachings require DIRECTOR approval only",
            applies_to_status=[TeachingStatus.PENDING_APPROVAL],
            enforces="AUTHORITY",
        ),
        ApprovalRule(
            rule_id="RULE_4",
            description="Review must complete within SLA",
            applies_to_status=[TeachingStatus.PENDING_REVIEW, TeachingStatus.PENDING_APPROVAL],
            enforces="TIMELINE",
        ),
        ApprovalRule(
            rule_id="RULE_5",
            description="Teaching cannot override rule engine or UC detection",
            applies_to_status=[TeachingStatus.SUBMITTED, TeachingStatus.PENDING_REVIEW],
            enforces="SCOPE",
        ),
    ]
    
    def __init__(self):
        self.approval_records: Dict[str, List['ApprovalRecord']] = {}
        self.violation_log: List['ViolationRecord'] = []
    
    def validate_teaching_submission(self, teaching: UserTeaching) -> Tuple[bool, List[str]]:
        """
        Validate teaching before submission.
        
        Returns: (is_valid, list_of_errors)
        """
        errors = []
        
        # Rule 1: Legal reference required
        for assertion in teaching.assertions:
            if not assertion.legal_references:
                errors.append(
                    f"Assertion '{assertion.assertion_id}' has no legal reference - REJECTED"
                )
        
        # Rule 2: Legal references must be active
        for assertion in teaching.assertions:
            for ref in assertion.legal_references:
                if not ref.is_active():
                    errors.append(
                        f"Assertion '{assertion.assertion_id}' cites inactive law: "
                        f"{ref.to_vietnamese_string()} - REJECTED"
                    )
        
        # Rule 5: Cannot override protected areas
        protected_targets = {
            "CONFIDENCE_THRESHOLD",
            "UC_DETECTION",
            "AUDIT_TRACE",
            "LEGAL_REFERENCE",
        }
        
        for assertion in teaching.assertions:
            assertion_text = (
                f"{assertion.condition_description_vi} "
                f"{assertion.action_description_vi}".lower()
            )
            for protected in protected_targets:
                if protected.lower() in assertion_text:
                    errors.append(
                        f"Assertion '{assertion.assertion_id}' attempts to override "
                        f"{protected} - REJECTED (HARD BOUNDARY)"
                    )
        
        return (len(errors) == 0, errors)
    
    def submit_teaching(
        self,
        teaching: UserTeaching,
    ) -> Tuple[bool, str]:
        """
        Submit teaching for approval.
        
        Returns: (success, message)
        """
        is_valid, errors = self.validate_teaching_submission(teaching)
        
        if not is_valid:
            self._log_violation(
                teaching.teaching_id,
                "SUBMISSION_VALIDATION_FAILED",
                "\n".join(errors),
            )
            return (False, f"Submission rejected: {errors[0]}")
        
        # Move to PENDING_REVIEW
        teaching.status = TeachingStatus.PENDING_REVIEW
        teaching.modified_at = datetime.now()
        
        self._record_approval_action(
            teaching_id=teaching.teaching_id,
            action="SUBMITTED",
            actor=teaching.submitted_by,
            actor_role=teaching.submitted_by_role,
            message=f"Teaching submitted by {teaching.submitted_by}",
        )
        
        return (True, f"Teaching {teaching.teaching_id} submitted for review")
    
    def review_teaching(
        self,
        teaching: UserTeaching,
        reviewer_name: str,
        reviewer_role: str,
        feedback: str,
        approved: bool,
    ) -> Tuple[bool, str]:
        """
        Legal review of teaching (non-approving).
        
        Returns: (success, message)
        """
        if teaching.status != TeachingStatus.PENDING_REVIEW:
            return (
                False,
                f"Cannot review teaching in {teaching.status} status. "
                f"Must be PENDING_REVIEW.",
            )
        
        teaching.reviewed_by = reviewer_name
        teaching.reviewed_at = datetime.now()
        teaching.review_feedback = feedback
        teaching.modified_at = datetime.now()
        
        if approved:
            # Move to PENDING_APPROVAL
            teaching.status = TeachingStatus.PENDING_APPROVAL
            action_msg = "Teaching approved by legal review"
        else:
            # Return to SUBMITTED for revision
            teaching.status = TeachingStatus.SUBMITTED
            action_msg = f"Teaching rejected by legal review: {feedback}"
        
        self._record_approval_action(
            teaching_id=teaching.teaching_id,
            action="REVIEWED",
            actor=reviewer_name,
            actor_role=reviewer_role,
            message=action_msg,
        )
        
        return (True, action_msg)
    
    def approve_teaching(
        self,
        teaching: UserTeaching,
        approver_name: str,
        approver_role: str,
        approval_notes: str = "",
    ) -> Tuple[bool, str]:
        """
        Final approval of teaching by authority.
        
        Returns: (success, message)
        """
        # Validate approver has authority
        if not self._can_approve(teaching.priority, approver_role):
            self._log_violation(
                teaching.teaching_id,
                "UNAUTHORIZED_APPROVAL_ATTEMPT",
                f"{approver_role} attempted to approve {teaching.priority} teaching",
            )
            return (
                False,
                f"{approver_role} cannot approve {teaching.priority} teachings. "
                f"Minimum required: {self._min_role_for_priority(teaching.priority)}",
            )
        
        if teaching.status != TeachingStatus.PENDING_APPROVAL:
            return (
                False,
                f"Cannot approve teaching in {teaching.status} status. "
                f"Must be PENDING_APPROVAL (after legal review).",
            )
        
        # APPROVED
        teaching.status = TeachingStatus.APPROVED
        teaching.approved_by = approver_name
        teaching.approved_at = datetime.now()
        teaching.approval_notes = approval_notes
        teaching.effective_from = datetime.now()  # Immediately effective
        teaching.modified_at = datetime.now()
        
        self._record_approval_action(
            teaching_id=teaching.teaching_id,
            action="APPROVED",
            actor=approver_name,
            actor_role=approver_role,
            message=f"Teaching approved by {approver_name} ({approver_role})",
        )
        
        return (True, f"Teaching {teaching.teaching_id} is now APPROVED and active")
    
    def reject_teaching(
        self,
        teaching: UserTeaching,
        rejecter_name: str,
        rejecter_role: str,
        reason: str,
    ) -> Tuple[bool, str]:
        """
        Reject teaching (can happen at any stage).
        
        Returns: (success, message)
        """
        teaching.status = TeachingStatus.REJECTED
        teaching.rejected_by = rejecter_name
        teaching.rejected_at = datetime.now()
        teaching.rejection_reason = reason
        teaching.modified_at = datetime.now()
        
        self._record_approval_action(
            teaching_id=teaching.teaching_id,
            action="REJECTED",
            actor=rejecter_name,
            actor_role=rejecter_role,
            message=f"Teaching rejected: {reason}",
        )
        
        return (True, f"Teaching {teaching.teaching_id} has been REJECTED")
    
    def archive_teaching(
        self,
        teaching: UserTeaching,
        archiver_name: str,
        reason: str = "Superseded or no longer applicable",
    ) -> Tuple[bool, str]:
        """
        Archive teaching (historical record, no longer active).
        
        Returns: (success, message)
        """
        teaching.status = TeachingStatus.ARCHIVED
        teaching.archived_at = datetime.now()
        teaching.archived_reason = reason
        teaching.modified_at = datetime.now()
        
        self._record_approval_action(
            teaching_id=teaching.teaching_id,
            action="ARCHIVED",
            actor=archiver_name,
            actor_role="DIRECTOR",
            message=f"Teaching archived: {reason}",
        )
        
        return (True, f"Teaching {teaching.teaching_id} has been archived")
    
    def check_sla_compliance(self, teaching: UserTeaching) -> Tuple[bool, str]:
        """
        Check if teaching review is within SLA.
        
        Returns: (is_compliant, message)
        """
        if teaching.submitted_at is None:
            return (True, "Teaching not yet submitted")
        
        elapsed = datetime.now() - teaching.submitted_at
        
        sla_map = {
            TeachingPriority.CRITICAL: timedelta(hours=24),
            TeachingPriority.HIGH: timedelta(hours=120),  # 5 days
            TeachingPriority.NORMAL: timedelta(hours=360),  # 15 days
            TeachingPriority.LOW: timedelta(hours=720),  # 30 days
        }
        
        sla = sla_map[teaching.priority]
        
        if elapsed > sla:
            return (
                False,
                f"SLA VIOLATED for {teaching.priority} teaching: "
                f"{elapsed.days}d {elapsed.seconds//3600}h elapsed, "
                f"SLA is {sla.days}d",
            )
        
        return (True, f"Teaching within SLA: {sla - elapsed} remaining")
    
    def get_approval_audit_trail(self, teaching_id: str) -> List[Dict]:
        """Get complete audit trail for teaching."""
        return [
            {
                "timestamp": record.timestamp,
                "action": record.action,
                "actor": record.actor,
                "actor_role": record.actor_role,
                "message": record.message,
            }
            for record in self.approval_records.get(teaching_id, [])
        ]
    
    def get_violations(self) -> List[Dict]:
        """Get all recorded violations."""
        return [
            {
                "teaching_id": v.teaching_id,
                "violation_type": v.violation_type,
                "details": v.details,
                "timestamp": v.timestamp,
            }
            for v in self.violation_log
        ]
    
    # Private methods
    
    def _can_approve(self, priority: TeachingPriority, approver_role: str) -> bool:
        """Check if role can approve this priority teaching."""
        if priority == TeachingPriority.CRITICAL:
            return approver_role == "DIRECTOR"  # DIRECTOR only
        return approver_role in ["DIRECTOR", "SUPERVISOR"]
    
    def _min_role_for_priority(self, priority: TeachingPriority) -> str:
        """Minimum role required to approve teaching."""
        if priority == TeachingPriority.CRITICAL:
            return "DIRECTOR"
        return "SUPERVISOR"
    
    def _record_approval_action(
        self,
        teaching_id: str,
        action: str,
        actor: str,
        actor_role: str,
        message: str,
    ) -> None:
        """Record approval action for audit trail."""
        record = ApprovalRecord(
            action=action,
            actor=actor,
            actor_role=actor_role,
            message=message,
        )
        if teaching_id not in self.approval_records:
            self.approval_records[teaching_id] = []
        self.approval_records[teaching_id].append(record)
    
    def _log_violation(
        self,
        teaching_id: str,
        violation_type: str,
        details: str,
    ) -> None:
        """Log policy violation for audit."""
        violation = ViolationRecord(
            teaching_id=teaching_id,
            violation_type=violation_type,
            details=details,
        )
        self.violation_log.append(violation)


@dataclass
class ApprovalRecord:
    """Immutable record of approval action."""
    action: str  # SUBMITTED, REVIEWED, APPROVED, REJECTED, ARCHIVED
    actor: str  # Who took action
    actor_role: str  # Role of actor
    message: str  # Details
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ViolationRecord:
    """Immutable record of policy violation."""
    teaching_id: str
    violation_type: str
    details: str
    timestamp: datetime = field(default_factory=datetime.now)


# Singleton instance
_APPROVAL_ENGINE: Optional[TeachingApprovalEngine] = None


def get_approval_engine() -> TeachingApprovalEngine:
    """Get singleton approval engine."""
    global _APPROVAL_ENGINE
    if _APPROVAL_ENGINE is None:
        _APPROVAL_ENGINE = TeachingApprovalEngine()
    return _APPROVAL_ENGINE