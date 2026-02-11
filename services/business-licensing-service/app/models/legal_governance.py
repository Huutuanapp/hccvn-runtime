# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/models/legal_governance.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): dataclasses, enum, datetime, typing, uuid
# Imports (VI): dataclasses, enum, datetime, typing, uuid
# Functions (EN): register_legal_document, get_legal_document, register_teaching, get_teaching, get_active_teachings, get_approved_teachings_for_procedure
# Functions (VI): register_legal_document, get_legal_document, register_teaching, get_teaching, get_active_teachings, get_approved_teachings_for_procedure
# Classes (EN): LegalDocumentType, LegalDocumentStatus, TeachingStatus, TeachingPriority, LegalReference, LegalDocument, TeachingAssertion, UserTeaching, TeachingApprovalPolicy
# Classes (VI): LegalDocumentType, LegalDocumentStatus, TeachingStatus, TeachingPriority, LegalReference, LegalDocument, TeachingAssertion, UserTeaching, TeachingApprovalPolicy
# Variables (EN): _LEGAL_DOCUMENTS_REGISTRY, _TEACHINGS_REGISTRY
# Variables (VI): _LEGAL_DOCUMENTS_REGISTRY, _TEACHINGS_REGISTRY
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
Legal Document Governance Models
Quản trị Tài liệu Pháp lý

Purpose: Enforce strict control over legal documents and teachings.
All teachings are governed by laws and cannot override them.

CONSTRAINT HIERARCHY (Non-negotiable):
1. Law (Luật - immutable, required for all teachings)
2. Rule Engine (Quy tắc - enforced by system logic)
3. User Teaching (Dạy dỗ - requires approval, audit, cannot override #1-2)
4. AI Advisor (Trợ tư vấn - follows teachings only if approved and within law)

Legal basis: Luật Doanh nghiệp 2020, Luật Giao dịch điện tử 2005
"""

from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
from typing import Optional, List, Dict
from uuid import uuid4


class LegalDocumentType(str, Enum):
    """Legal document types per Vietnam law."""
    LAW = "LAW"  # Luật (national law)
    DECREE = "DECREE"  # Nghị định (government decree)
    CIRCULAR = "CIRCULAR"  # Thông tư (ministry circular)
    DECISION = "DECISION"  # Quyết định (government decision)
    GUIDANCE = "GUIDANCE"  # Hướng dẫn (official guidance)


class LegalDocumentStatus(str, Enum):
    """Status of legal document in system."""
    ACTIVE = "ACTIVE"  # In effect
    SUPERSEDED = "SUPERSEDED"  # Replaced by newer law
    ARCHIVED = "ARCHIVED"  # Historical reference
    DRAFT = "DRAFT"  # Not yet approved


class TeachingStatus(str, Enum):
    """Status of user teaching in workflow."""
    SUBMITTED = "SUBMITTED"  # Officer submitted teaching
    PENDING_REVIEW = "PENDING_REVIEW"  # Awaiting legal review
    PENDING_APPROVAL = "PENDING_APPROVAL"  # Awaiting final approval
    APPROVED = "APPROVED"  # Approved by authority
    REJECTED = "REJECTED"  # Rejected, returned to submitter
    ARCHIVED = "ARCHIVED"  # Historical record


class TeachingPriority(str, Enum):
    """Priority level affects review timeline."""
    CRITICAL = "CRITICAL"  # <24 hours (procedure-breaking issue)
    HIGH = "HIGH"  # <5 days (frequent error)
    NORMAL = "NORMAL"  # <15 days (process improvement)
    LOW = "LOW"  # <30 days (edge case, optimization)


@dataclass(frozen=True)
class LegalReference:
    """
    Immutable legal basis for teaching.
    
    每個teaching必須引用至少一項法律來源。
    Every teaching MUST cite at least one legal source.
    """
    document_type: LegalDocumentType
    document_name: str  # "Luật Doanh nghiệp 2020"
    document_code: str  # "91/2020/QH14"
    article_number: int  # "Điều 22"
    clause: Optional[str] = None  # "Khoản 1"
    effective_date: Optional[datetime] = None  # When law came into effect
    superseded_date: Optional[datetime] = None  # When replaced (None = still active)
    
    def is_active(self, as_of: Optional[datetime] = None) -> bool:
        """Check if this legal reference is still in effect."""
        check_date = as_of or datetime.now()
        if self.effective_date and check_date < self.effective_date:
            return False  # Not yet in effect
        if self.superseded_date and check_date >= self.superseded_date:
            return False  # Superseded
        return True
    
    def to_vietnamese_string(self) -> str:
        """Format as Vietnamese legal citation."""
        result = f"{self.document_type.value}: {self.document_name}"
        if self.document_code:
            result += f" ({self.document_code})"
        result += f", Điều {self.article_number}"
        if self.clause:
            result += f", {self.clause}"
        return result


@dataclass
class LegalDocument:
    """
    Immutable legal document governance.
    
    Source of truth for legal constraints on teachings.
    Cannot be modified after creation - only superseded by newer versions.
    """
    document_id: str = field(default_factory=lambda: f"LEG-{uuid4().hex[:12].upper()}")
    document_type: LegalDocumentType = LegalDocumentType.LAW
    document_name: str = ""  # "Luật Doanh nghiệp 2020"
    document_code: str = ""  # "91/2020/QH14"
    effective_date: datetime = field(default_factory=datetime.now)
    superseded_by_document_id: Optional[str] = None  # Reference to newer version
    status: LegalDocumentStatus = LegalDocumentStatus.ACTIVE
    
    # Content
    full_text_vietnamese: str = ""
    full_text_english: Optional[str] = None
    
    # Governance
    published_by: str = ""  # "Quốc hội" (National Assembly)
    last_amended_date: Optional[datetime] = None
    source_url: Optional[str] = None
    
    # Audit trail
    created_at: datetime = field(default_factory=datetime.now)
    created_by: str = ""  # System administrator
    
    def __post_init__(self):
        """Validate legal document."""
        if not self.document_name:
            raise ValueError("Document name required")
        if not self.published_by:
            raise ValueError("Publisher required")
        if self.superseded_by_document_id and self.status != LegalDocumentStatus.SUPERSEDED:
            raise ValueError("Document marked superseded but status not SUPERSEDED")


@dataclass
class TeachingAssertion:
    """
    Single teachable assertion from officer.
    
    Example: "If applicant provides certified copy of CCCD, 
    then do not require original CCCD (per Art. 22, Clause 1, Enterprise Law 2020)"
    
    Assertions are immutable after teaching is submitted.
    """
    assertion_id: str = field(default_factory=lambda: f"ASS-{uuid4().hex[:12].upper()}")
    
    # What to teach
    condition_description_vi: str = ""  # "Ứng viên cung cấp bản sao công chứng CCCD"
    condition_description_en: str = ""  # "Applicant provides certified copy of CCCD"
    
    action_description_vi: str = ""  # "Không yêu cầu CCCD gốc"
    action_description_en: str = ""  # "Do not request original CCCD"
    
    # Why (legal basis)
    legal_references: List[LegalReference] = field(default_factory=list)
    
    # Who this applies to
    applicant_type: Optional[str] = None  # "STARTUP", "SME", "CORPORATION" (None = all)
    procedure_codes: List[str] = field(default_factory=list)  # ["UC01", "UC02"] or [] = all
    
    # Risk assessment
    estimated_impact: str = ""  # "Reduce deficiency notices by ~5%"
    potential_legal_risk: str = ""  # "Low - explicitly covered by Article 22"
    
    # Audit trail
    created_at: datetime = field(default_factory=datetime.now)
    created_by: str = ""  # Officer submitting
    
    def __post_init__(self):
        """Validate assertion."""
        if not self.condition_description_vi:
            raise ValueError("Condition description (VI) required")
        if not self.action_description_vi:
            raise ValueError("Action description (VI) required")
        if not self.legal_references:
            raise ValueError("CRITICAL: At least one legal reference required")
        
        # Validate all legal references are active
        inactive_refs = [ref for ref in self.legal_references if not ref.is_active()]
        if inactive_refs:
            raise ValueError(f"Cannot base teaching on inactive laws: {inactive_refs}")


@dataclass
class UserTeaching:
    """
    User teaching with complete governance and approval workflow.
    
    Immutable record of what an officer taught the system.
    """
    teaching_id: str = field(default_factory=lambda: f"TEA-{uuid4().hex[:12].upper()}")
    
    # What is being taught
    assertions: List[TeachingAssertion] = field(default_factory=list)
    
    # Who submitted
    submitted_by: str = ""  # Officer name/ID
    submitted_by_role: str = ""  # "RESPONSIBLE_OFFICER", "SUPERVISOR", "DIRECTOR"
    submitted_at: datetime = field(default_factory=datetime.now)
    
    # Documentation
    title_vi: str = ""
    title_en: str = ""
    description_vi: str = ""
    description_en: str = ""
    business_rationale: str = ""  # Why this teaching is needed
    
    # Process governance
    status: TeachingStatus = TeachingStatus.SUBMITTED
    priority: TeachingPriority = TeachingPriority.NORMAL
    
    # Workflow tracking
    reviewed_by: Optional[str] = None  # Legal reviewer
    reviewed_at: Optional[datetime] = None
    review_feedback: Optional[str] = None
    
    approved_by: Optional[str] = None  # Final approval authority
    approved_at: Optional[datetime] = None
    approval_notes: Optional[str] = None
    
    rejected_by: Optional[str] = None
    rejected_at: Optional[datetime] = None
    rejection_reason: Optional[str] = None
    
    # Effective period
    effective_from: Optional[datetime] = None  # When teaching starts
    effective_until: Optional[datetime] = None  # When teaching expires (None = permanent)
    
    # Audit trail
    created_at: datetime = field(default_factory=datetime.now)
    modified_at: Optional[datetime] = None
    archived_at: Optional[datetime] = None
    archived_reason: Optional[str] = None
    
    def __post_init__(self):
        """Validate teaching."""
        if not self.title_vi:
            raise ValueError("Title (VI) required")
        if not self.assertions:
            raise ValueError("At least one assertion required")
        if not self.submitted_by:
            raise ValueError("Submitter identity required")
        
        # Validate status transitions
        valid_statuses = {
            TeachingStatus.SUBMITTED,
            TeachingStatus.PENDING_REVIEW,
            TeachingStatus.PENDING_APPROVAL,
            TeachingStatus.APPROVED,
            TeachingStatus.REJECTED,
            TeachingStatus.ARCHIVED,
        }
        if self.status not in valid_statuses:
            raise ValueError(f"Invalid status: {self.status}")
    
    def can_approve(self, approver_role: str) -> bool:
        """Check if this role can approve teaching."""
        # Approval rules: DIRECTOR or SUPERVISOR can approve
        # But DIRECTOR approval required for CRITICAL priority
        if self.priority == TeachingPriority.CRITICAL:
            return approver_role == "DIRECTOR"
        return approver_role in ["DIRECTOR", "SUPERVISOR"]
    
    def is_active(self, as_of: Optional[datetime] = None) -> bool:
        """Check if teaching is currently active and approved."""
        check_date = as_of or datetime.now()
        
        # Must be APPROVED status
        if self.status != TeachingStatus.APPROVED:
            return False
        
        # Check effective period
        if self.effective_from and check_date < self.effective_from:
            return False
        if self.effective_until and check_date >= self.effective_until:
            return False
        
        return True


@dataclass
class TeachingApprovalPolicy:
    """
    Policy controlling what can be taught.
    
    Implements priority rules:
    1. Cannot contradict active laws (LegalReference must be active)
    2. Cannot override rule engine decisions
    3. Cannot be applied without human approval
    4. Must cite legal basis
    """
    policy_id: str = field(default_factory=lambda: f"POL-{uuid4().hex[:12].upper()}")
    
    # Rules
    require_legal_reference: bool = True  # Must cite law
    require_legal_review: bool = True  # Must pass legal review
    min_approval_level: str = "SUPERVISOR"  # Minimum role to approve
    
    # Priority timelines
    critical_review_sla_hours: int = 24
    high_review_sla_hours: int = 120  # 5 days
    normal_review_sla_hours: int = 360  # 15 days
    low_review_sla_hours: int = 720  # 30 days
    
    # Scope control
    allowed_teaching_types: List[str] = field(
        default_factory=lambda: [
            "DEFICIENCY_WAIVER",  # Can waive documented deficiency
            "ACCEPTANCE_ALTERNATIVE",  # Accept alternative document
            "PROCESS_CLARIFICATION",  # Clarify ambiguous procedure
            "INTERPRETATION_GUIDANCE",  # Interpret law application
        ]
    )
    
    # What CANNOT be taught (hard boundaries)
    prohibited_override_targets: List[str] = field(
        default_factory=lambda: [
            "CONFIDENCE_THRESHOLD",  # Cannot lower AI confidence threshold
            "UC_DETECTION",  # Cannot change use case detection
            "AUDIT_TRACE",  # Cannot modify audit trail
            "LEGAL_REFERENCE",  # Cannot contradict laws
        ]
    )
    
    created_at: datetime = field(default_factory=datetime.now)
    created_by: str = ""  # Administrator


# Singleton registry of legal documents
_LEGAL_DOCUMENTS_REGISTRY: Dict[str, LegalDocument] = {}

# Singleton registry of teachings
_TEACHINGS_REGISTRY: Dict[str, UserTeaching] = {}


def register_legal_document(doc: LegalDocument) -> None:
    """Register legal document (idempotent, immutable)."""
    if doc.document_id in _LEGAL_DOCUMENTS_REGISTRY:
        existing = _LEGAL_DOCUMENTS_REGISTRY[doc.document_id]
        # Verify same content
        if existing.document_code != doc.document_code:
            raise ValueError(
                f"Document {doc.document_id} already registered with different code"
            )
    _LEGAL_DOCUMENTS_REGISTRY[doc.document_id] = doc


def get_legal_document(doc_id: str) -> Optional[LegalDocument]:
    """Retrieve registered legal document."""
    return _LEGAL_DOCUMENTS_REGISTRY.get(doc_id)


def register_teaching(teaching: UserTeaching) -> None:
    """Register user teaching (idempotent)."""
    _TEACHINGS_REGISTRY[teaching.teaching_id] = teaching


def get_teaching(teaching_id: str) -> Optional[UserTeaching]:
    """Retrieve user teaching."""
    return _TEACHINGS_REGISTRY.get(teaching_id)


def get_active_teachings() -> List[UserTeaching]:
    """Get all currently active teachings (for AI Advisor integration)."""
    now = datetime.now()
    return [
        teaching
        for teaching in _TEACHINGS_REGISTRY.values()
        if teaching.is_active(as_of=now)
    ]


def get_approved_teachings_for_procedure(procedure_code: str) -> List[UserTeaching]:
    """Get approved teachings applicable to procedure."""
    active = get_active_teachings()
    return [
        teaching
        for teaching in active
        if not teaching.assertions[0].procedure_codes or procedure_code in teaching.assertions[0].procedure_codes
    ]