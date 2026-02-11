# ============================================
# File: hccvn-runtime/services/business-licensing-service/tests/test_uc05_workflow.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): datetime, pytest, uuid, app.services.workflows.state_machine, app.services.workflows.uc05_business_line_change_workflow, app.services.workflows.models
# Imports (VI): datetime, pytest, uuid, app.services.workflows.state_machine, app.services.workflows.uc05_business_line_change_workflow, app.services.workflows.models
# Functions (EN): test_validate_request_valid, test_validate_vsic_codes_valid, test_validate_business_line_changes_valid, test_validate_effective_date_valid, test_validate_authorization_valid, test_apply_state_transition_valid, test_validate_request_missing_enterprise_id, test_validate_request_invalid_enterprise_id, test_validate_request_invalid_submission_method, test_validate_request_missing_requester_role, test_validate_vsic_codes_no_changes, test_validate_vsic_codes_overlap, test_validate_effective_date_missing, test_validate_effective_date_in_past, test_validate_effective_date_too_soon, test_validate_effective_date_too_far, test_validate_authorization_invalid_role, test_generate_amendment_id_format, test_generate_multiple_amendment_ids
# Functions (VI): test_validate_request_valid, test_validate_vsic_codes_valid, test_validate_business_line_changes_valid, test_validate_effective_date_valid, test_validate_authorization_valid, test_apply_state_transition_valid, test_validate_request_missing_enterprise_id, test_validate_request_invalid_enterprise_id, test_validate_request_invalid_submission_method, test_validate_request_missing_requester_role, test_validate_vsic_codes_no_changes, test_validate_vsic_codes_overlap, test_validate_effective_date_missing, test_validate_effective_date_in_past, test_validate_effective_date_too_soon, test_validate_effective_date_too_far, test_validate_authorization_invalid_role, test_generate_amendment_id_format, test_generate_multiple_amendment_ids
# Classes (EN): none
# Classes (VI): none
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""UC-05 Business Line Change workflow tests.

EN: Tests for UC-05 Business Line Change workflow
VI: Kiểm thử cho quy trình thay đổi ngành nghề kinh doanh UC-05
"""

from datetime import datetime, timezone, date, timedelta
import pytest
import uuid

from app.services.workflows.state_machine import BusinessState
from app.services.workflows.uc05_business_line_change_workflow import (
    UC05BusinessLineChangeWorkflow,
    UC05WorkflowContext,
)
from app.services.workflows.models import WorkflowType, StepResult


# ============================================================================
# POSITIVE TESTS
# ============================================================================

@pytest.mark.asyncio
async def test_validate_request_valid():
    """Test validate_request with valid data."""
    orchestrator = UC05BusinessLineChangeWorkflow()
    context = UC05WorkflowContext(
        workflow_id=str(uuid.uuid4()),
        workflow_type=WorkflowType.AMENDMENT,
        request_data={
            "enterprise_id": "ENT-2025-001001",
            "requested_business_lines": ["4711"],
            "removed_business_lines": [],
            "effective_date": "2026-02-01",
            "submission_method": "ELECTRONIC",
            "supporting_documents": ["business_plan.pdf"],
            "requester_role": "LEGAL_REPRESENTATIVE",
        },
    )
    
    result = await orchestrator.validate_request(context)
    
    assert result.success is True
    assert context.enterprise_id == "ENT-2025-001001"


@pytest.mark.asyncio
async def test_validate_vsic_codes_valid():
    """Test validate_vsic_codes with valid codes."""
    orchestrator = UC05BusinessLineChangeWorkflow()
    context = UC05WorkflowContext(
        workflow_id=str(uuid.uuid4()),
        workflow_type=WorkflowType.AMENDMENT,
        request_data={
            "requested_business_lines": ["4711"],
            "removed_business_lines": [],
        },
    )
    
    result = await orchestrator.validate_vsic_codes(context)
    
    assert result.success is True


@pytest.mark.asyncio
async def test_validate_business_line_changes_valid():
    """Test validate_business_line_changes with valid changes."""
    orchestrator = UC05BusinessLineChangeWorkflow()
    context = UC05WorkflowContext(
        workflow_id=str(uuid.uuid4()),
        workflow_type=WorkflowType.AMENDMENT,
        request_data={},
        requested_business_lines=["4711"],
        removed_business_lines=[],
    )
    
    result = await orchestrator.validate_business_line_changes(context)
    
    assert result.success is True


@pytest.mark.asyncio
async def test_validate_effective_date_valid():
    """Test validate_effective_date with valid future date."""
    orchestrator = UC05BusinessLineChangeWorkflow()
    future_date = (datetime.now(timezone.utc).date() + timedelta(days=10)).isoformat()
    context = UC05WorkflowContext(
        workflow_id=str(uuid.uuid4()),
        workflow_type=WorkflowType.AMENDMENT,
        request_data={
            "enterprise_id": "ENT-2025-001003",
            "effective_date": future_date,
        },
    )
    
    result = await orchestrator.validate_effective_date(context)
    
    assert result.success is True


@pytest.mark.asyncio
async def test_validate_authorization_valid():
    """Test validate_authorization with valid requester."""
    orchestrator = UC05BusinessLineChangeWorkflow()
    context = UC05WorkflowContext(
        workflow_id=str(uuid.uuid4()),
        workflow_type=WorkflowType.AMENDMENT,
        requester_role="LEGAL_REPRESENTATIVE",
    )
    
    result = await orchestrator.validate_authorization(context)
    
    assert result.success is True


@pytest.mark.asyncio
async def test_apply_state_transition_valid():
    """Test apply_state_transition for REGISTERED→AMENDING."""
    orchestrator = UC05BusinessLineChangeWorkflow()
    context = UC05WorkflowContext(
        workflow_id=str(uuid.uuid4()),
        workflow_type=WorkflowType.AMENDMENT,
    )
    
    result = await orchestrator.apply_state_transition(context)
    
    assert result.success is True


# ============================================================================
# NEGATIVE TESTS - VALIDATE_REQUEST
# ============================================================================

@pytest.mark.asyncio
async def test_validate_request_missing_enterprise_id():
    """Test validate_request rejects missing enterprise ID."""
    orchestrator = UC05BusinessLineChangeWorkflow()
    context = UC05WorkflowContext(
        workflow_id=str(uuid.uuid4()),
        workflow_type=WorkflowType.AMENDMENT,
        request_data={
            "requested_business_lines": ["4711"],
            "submission_method": "PAPER",
            "requester_role": "LEGAL_REPRESENTATIVE",
        },
    )
    
    result = await orchestrator.validate_request(context)
    
    assert result.success is False
    assert any("ENTERPRISE_ID_REQUIRED" in str(e) for e in result.errors)


@pytest.mark.asyncio
async def test_validate_request_invalid_enterprise_id():
    """Test validate_request rejects invalid enterprise ID format."""
    orchestrator = UC05BusinessLineChangeWorkflow()
    context = UC05WorkflowContext(
        workflow_id=str(uuid.uuid4()),
        workflow_type=WorkflowType.AMENDMENT,
        request_data={
            "enterprise_id": "INVALID-123",
            "submission_method": "PAPER",
            "requester_role": "LEGAL_REPRESENTATIVE",
        },
    )
    
    result = await orchestrator.validate_request(context)
    
    assert result.success is False
    assert any("ENTERPRISE_ID_INVALID" in str(e) for e in result.errors)


@pytest.mark.asyncio
async def test_validate_request_invalid_submission_method():
    """Test validate_request rejects invalid submission method."""
    orchestrator = UC05BusinessLineChangeWorkflow()
    context = UC05WorkflowContext(
        workflow_id=str(uuid.uuid4()),
        workflow_type=WorkflowType.AMENDMENT,
        request_data={
            "enterprise_id": "ENT-2025-001004",
            "submission_method": "INVALID",
            "requester_role": "LEGAL_REPRESENTATIVE",
        },
    )
    
    result = await orchestrator.validate_request(context)
    
    assert result.success is False
    assert any("INVALID_SUBMISSION_METHOD" in str(e) for e in result.errors)


@pytest.mark.asyncio
async def test_validate_request_missing_requester_role():
    """Test validate_request rejects missing requester role."""
    orchestrator = UC05BusinessLineChangeWorkflow()
    context = UC05WorkflowContext(
        workflow_id=str(uuid.uuid4()),
        workflow_type=WorkflowType.AMENDMENT,
        request_data={
            "enterprise_id": "ENT-2025-001005",
            "submission_method": "PAPER",
        },
    )
    
    result = await orchestrator.validate_request(context)
    
    assert result.success is False
    assert any("REQUESTER_ROLE_REQUIRED" in str(e) for e in result.errors)


# ============================================================================
# NEGATIVE TESTS - VALIDATE_VSIC_CODES
# ============================================================================

@pytest.mark.asyncio
async def test_validate_vsic_codes_no_changes():
    """Test validate_vsic_codes rejects empty changes."""
    orchestrator = UC05BusinessLineChangeWorkflow()
    context = UC05WorkflowContext(
        workflow_id=str(uuid.uuid4()),
        workflow_type=WorkflowType.AMENDMENT,
        request_data={
            "requested_business_lines": [],
            "removed_business_lines": [],
        },
    )
    
    result = await orchestrator.validate_vsic_codes(context)
    
    assert result.success is False
    assert any("NO_CHANGES_REQUESTED" in str(e) for e in result.errors)


@pytest.mark.asyncio
async def test_validate_vsic_codes_overlap():
    """Test validate_vsic_codes rejects overlapping codes."""
    orchestrator = UC05BusinessLineChangeWorkflow()
    context = UC05WorkflowContext(
        workflow_id=str(uuid.uuid4()),
        workflow_type=WorkflowType.AMENDMENT,
        request_data={
            "requested_business_lines": ["4711"],
            "removed_business_lines": ["4711"],
        },
    )
    
    result = await orchestrator.validate_vsic_codes(context)
    
    assert result.success is False
    assert any("VSIC_CODE_CONFLICT" in str(e) for e in result.errors)


# ============================================================================
# NEGATIVE TESTS - VALIDATE_EFFECTIVE_DATE
# ============================================================================

@pytest.mark.asyncio
async def test_validate_effective_date_missing():
    """Test validate_effective_date rejects missing date."""
    orchestrator = UC05BusinessLineChangeWorkflow()
    context = UC05WorkflowContext(
        workflow_id=str(uuid.uuid4()),
        workflow_type=WorkflowType.AMENDMENT,
        request_data={},
    )
    
    result = await orchestrator.validate_effective_date(context)
    
    assert result.success is False
    assert any("EFFECTIVE_DATE_REQUIRED" in str(e) for e in result.errors)


@pytest.mark.asyncio
async def test_validate_effective_date_in_past():
    """Test validate_effective_date rejects past date."""
    orchestrator = UC05BusinessLineChangeWorkflow()
    past_date = (datetime.now(timezone.utc).date() - timedelta(days=1)).isoformat()
    context = UC05WorkflowContext(
        workflow_id=str(uuid.uuid4()),
        workflow_type=WorkflowType.AMENDMENT,
        request_data={
            "effective_date": past_date,
        },
    )
    
    result = await orchestrator.validate_effective_date(context)
    
    assert result.success is False
    assert any("EFFECTIVE_DATE_IN_PAST" in str(e) for e in result.errors)


@pytest.mark.asyncio
async def test_validate_effective_date_too_soon():
    """Test validate_effective_date rejects date less than 7 days away."""
    orchestrator = UC05BusinessLineChangeWorkflow()
    soon_date = (datetime.now(timezone.utc).date() + timedelta(days=3)).isoformat()
    context = UC05WorkflowContext(
        workflow_id=str(uuid.uuid4()),
        workflow_type=WorkflowType.AMENDMENT,
        request_data={
            "effective_date": soon_date,
        },
    )
    
    result = await orchestrator.validate_effective_date(context)
    
    assert result.success is False
    assert any("EFFECTIVE_DATE_TOO_SOON" in str(e) for e in result.errors)


@pytest.mark.asyncio
async def test_validate_effective_date_too_far():
    """Test validate_effective_date rejects date more than 1 year away."""
    orchestrator = UC05BusinessLineChangeWorkflow()
    far_date = (datetime.now(timezone.utc).date() + timedelta(days=400)).isoformat()
    context = UC05WorkflowContext(
        workflow_id=str(uuid.uuid4()),
        workflow_type=WorkflowType.AMENDMENT,
        request_data={
            "effective_date": far_date,
        },
    )
    
    result = await orchestrator.validate_effective_date(context)
    
    assert result.success is False
    assert any("EFFECTIVE_DATE_TOO_FAR" in str(e) for e in result.errors)


# ============================================================================
# NEGATIVE TESTS - VALIDATE_AUTHORIZATION
# ============================================================================

@pytest.mark.asyncio
async def test_validate_authorization_invalid_role():
    """Test validate_authorization rejects invalid requester role."""
    orchestrator = UC05BusinessLineChangeWorkflow()
    context = UC05WorkflowContext(
        workflow_id=str(uuid.uuid4()),
        workflow_type=WorkflowType.AMENDMENT,
        requester_role="INVALID_ROLE",
    )
    
    result = await orchestrator.validate_authorization(context)
    
    assert result.success is False
    assert any("UNAUTHORIZED_REQUESTER" in str(e) for e in result.errors)


# ============================================================================
# INTEGRATION TESTS
# ============================================================================

@pytest.mark.asyncio
async def test_generate_amendment_id_format():
    """Test amendment ID generation format."""
    orchestrator = UC05BusinessLineChangeWorkflow()
    
    amendment_id = orchestrator.generate_amendment_id()
    
    # Verify format: AMD-YYYY-NNNNNN
    assert amendment_id.startswith("AMD-")
    parts = amendment_id.split("-")
    assert len(parts) == 3
    assert parts[0] == "AMD"
    assert len(parts[1]) == 4  # Year
    assert parts[1].isdigit()
    assert len(parts[2]) == 6  # Sequence
    assert parts[2].isdigit()


@pytest.mark.asyncio
async def test_generate_multiple_amendment_ids():
    """Test that multiple amendment IDs are unique."""
    orchestrator = UC05BusinessLineChangeWorkflow()
    
    id1 = orchestrator.generate_amendment_id()
    id2 = orchestrator.generate_amendment_id()
    
    # IDs should be different
    assert id1 != id2
