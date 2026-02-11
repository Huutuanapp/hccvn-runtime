# ============================================
# File: hccvn-runtime/services/business-licensing-service/tests/test_uc03_workflow.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): datetime, pytest, app.schemas.contracts_uc03_ext, app.services.workflows.models, app.services.workflows.state_machine, app.services.workflows.uc03_termination_workflow
# Imports (VI): datetime, pytest, app.schemas.contracts_uc03_ext, app.services.workflows.models, app.services.workflows.state_machine, app.services.workflows.uc03_termination_workflow
# Functions (EN): test_execute_termination_to_terminating_state, test_execute_suspension_to_suspended_state, test_invalid_registration_format_returns_error, test_merger_requires_successor_entity, test_legal_dissolution_requires_court_decision
# Functions (VI): test_execute_termination_to_terminating_state, test_execute_suspension_to_suspended_state, test_invalid_registration_format_returns_error, test_merger_requires_successor_entity, test_legal_dissolution_requires_court_decision
# Classes (EN): none
# Classes (VI): none
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
Tests for UC-03 Suspension/Termination workflow orchestrator.
"""

from datetime import date

import pytest

from app.schemas.contracts_uc03_ext import SubmissionMethod, TerminationReason
from app.services.workflows.models import UC03WorkflowContext, WorkflowType
from app.services.workflows.state_machine import BusinessState
from app.services.workflows.uc03_termination_workflow import UC03TerminationWorkflow


@pytest.mark.asyncio
async def test_execute_termination_to_terminating_state():
    orchestrator = UC03TerminationWorkflow()
    request_data = {
        "registration_id": "REG-2025-000111",
        "dissolution_date": date.today(),
        "termination_reason": TerminationReason.BUSINESS_FAILURE,
        "submitted_by": "CITIZEN-123",
        "submission_method": SubmissionMethod.PAPER,
    }
    context = UC03WorkflowContext(
        workflow_id="wf-uc03-1",
        workflow_type=WorkflowType.SUSPENSION_TERMINATION,
        registration_id="REG-2025-000111",
        request_data=request_data,
    )

    result = await orchestrator.execute(context)

    assert result.success is True
    assert result.errors == []
    assert result.response is not None
    assert result.response.status == BusinessState.TERMINATING.value
    assert result.response.termination_id.startswith("TRM-")
    assert context.current_state == BusinessState.TERMINATING


@pytest.mark.asyncio
async def test_execute_suspension_to_suspended_state():
    orchestrator = UC03TerminationWorkflow()
    request_data = {
        "registration_id": "REG-2025-000222",
        "dissolution_date": date.today(),
        "termination_reason": TerminationReason.VOLUNTARY_DISSOLUTION,
        "dissolution_type": "SUSPENSION",
        "submitted_by": "CITIZEN-456",
        "submission_method": SubmissionMethod.PAPER,
    }
    context = UC03WorkflowContext(
        workflow_id="wf-uc03-2",
        workflow_type=WorkflowType.SUSPENSION_TERMINATION,
        registration_id="REG-2025-000222",
        request_data=request_data,
    )

    result = await orchestrator.execute(context)

    assert result.success is True
    assert result.response is not None
    assert result.response.status == BusinessState.SUSPENDED.value
    assert context.current_state == BusinessState.SUSPENDED


@pytest.mark.asyncio
async def test_invalid_registration_format_returns_error():
    orchestrator = UC03TerminationWorkflow()
    request_data = {
        "registration_id": "INVALID",
        "dissolution_date": date.today(),
        "termination_reason": TerminationReason.BUSINESS_FAILURE,
        "submitted_by": "CITIZEN-789",
        "submission_method": SubmissionMethod.PAPER,
    }
    context = UC03WorkflowContext(
        workflow_id="wf-uc03-3",
        workflow_type=WorkflowType.SUSPENSION_TERMINATION,
        registration_id="INVALID",
        request_data=request_data,
    )

    result = await orchestrator.execute(context)

    assert result.success is False
    assert any(error.get("error") == "REGISTRATION_NOT_FOUND" for error in result.errors)


@pytest.mark.asyncio
async def test_merger_requires_successor_entity():
    orchestrator = UC03TerminationWorkflow()
    request_data = {
        "registration_id": "REG-2025-000333",
        "dissolution_date": date.today(),
        "termination_reason": TerminationReason.MERGER_CONSOLIDATION,
        "submitted_by": "CITIZEN-999",
        "submission_method": SubmissionMethod.PAPER,
    }
    context = UC03WorkflowContext(
        workflow_id="wf-uc03-4",
        workflow_type=WorkflowType.SUSPENSION_TERMINATION,
        registration_id="REG-2025-000333",
        request_data=request_data,
    )

    result = await orchestrator.execute(context)

    assert result.success is False
    assert any("successor_entity_id" in err.get("message", "") for err in result.errors)


@pytest.mark.asyncio
async def test_legal_dissolution_requires_court_decision():
    orchestrator = UC03TerminationWorkflow()
    request_data = {
        "registration_id": "REG-2025-000444",
        "dissolution_date": date.today(),
        "termination_reason": TerminationReason.LEGAL_DISSOLUTION,
        "submitted_by": "CITIZEN-888",
        "submission_method": SubmissionMethod.PAPER,
    }
    context = UC03WorkflowContext(
        workflow_id="wf-uc03-5",
        workflow_type=WorkflowType.SUSPENSION_TERMINATION,
        registration_id="REG-2025-000444",
        request_data=request_data,
    )

    result = await orchestrator.execute(context)

    assert result.success is False
    assert any("court_decision_number" in err.get("message", "") for err in result.errors)
