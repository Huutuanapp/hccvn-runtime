# ============================================
# File: hccvn-runtime/services/business-licensing-service/tests/test_uc04_workflow.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): datetime, pytest, app.services.workflows.state_machine, app.services.workflows.uc04_authorization_workflow, app.services.workflows.models
# Imports (VI): datetime, pytest, app.services.workflows.state_machine, app.services.workflows.uc04_authorization_workflow, app.services.workflows.models
# Functions (EN): test_authorization_success, test_invalid_registration_format, test_missing_scope_fails, test_missing_authorized_person_fails, test_apply_state_transition_sets_authorized_state, test_invalid_authorization_method, test_invalid_person_id_format, test_excessive_scope_count, test_invalid_scope_values, test_missing_authorization_method, test_empty_authorization_scope, test_registration_id_not_found, test_excessive_delegation_depth, test_negative_delegation_depth, test_insufficient_validity_period, test_excessive_validity_period, test_scope_conflict_financial_and_contracts, test_malformed_authorization_id_prefix, test_privilege_escalation_attempt, test_custom_validity_period_applied
# Functions (VI): test_authorization_success, test_invalid_registration_format, test_missing_scope_fails, test_missing_authorized_person_fails, test_apply_state_transition_sets_authorized_state, test_invalid_authorization_method, test_invalid_person_id_format, test_excessive_scope_count, test_invalid_scope_values, test_missing_authorization_method, test_empty_authorization_scope, test_registration_id_not_found, test_excessive_delegation_depth, test_negative_delegation_depth, test_insufficient_validity_period, test_excessive_validity_period, test_scope_conflict_financial_and_contracts, test_malformed_authorization_id_prefix, test_privilege_escalation_attempt, test_custom_validity_period_applied
# Classes (EN): none
# Classes (VI): none
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""UC-04 Authorization workflow tests."""

from datetime import datetime
import pytest

from app.services.workflows.state_machine import BusinessState
from app.services.workflows.uc04_authorization_workflow import UC04AuthorizationWorkflow, UC04WorkflowContext
from app.services.workflows.models import WorkflowType


@pytest.mark.asyncio
async def test_authorization_success():
    orchestrator = UC04AuthorizationWorkflow()
    request_data = {
        "registration_id": "REG-2025-000999",
        "authorization_method": "POWER_OF_ATTORNEY",
        "authorized_person": "CITIZEN-123",
        "authorization_scope": ["SUBMIT_APPLICATIONS", "RECEIVE_LICENSES"],
    }
    context = UC04WorkflowContext(
        workflow_id="wf-uc04-1",
        workflow_type=WorkflowType.AUTHORIZATION,
        request_data=request_data,
    )

    result = await orchestrator.execute(context)

    assert result.success is True
    assert result.response["authorization_id"].startswith("AUTH-")
    assert result.response["state"] == BusinessState.AUTHORIZED.value
    assert context.current_state == BusinessState.AUTHORIZED


@pytest.mark.asyncio
async def test_invalid_registration_format():
    orchestrator = UC04AuthorizationWorkflow()
    request_data = {
        "registration_id": "INVALID",
        "authorization_method": "POWER_OF_ATTORNEY",
        "authorized_person": "CITIZEN-123",
        "authorization_scope": ["SUBMIT_APPLICATIONS"],
    }
    context = UC04WorkflowContext(
        workflow_id="wf-uc04-2",
        workflow_type=WorkflowType.AUTHORIZATION,
        request_data=request_data,
    )

    result = await orchestrator.execute(context)

    assert result.success is False
    assert any(err.get("error") == "REGISTRATION_NOT_FOUND" for err in result.errors)


@pytest.mark.asyncio
async def test_missing_scope_fails():
    orchestrator = UC04AuthorizationWorkflow()
    request_data = {
        "registration_id": "REG-2025-000888",
        "authorization_method": "POWER_OF_ATTORNEY",
        "authorized_person": "CITIZEN-123",
        "authorization_scope": [],
    }
    context = UC04WorkflowContext(
        workflow_id="wf-uc04-3",
        workflow_type=WorkflowType.AUTHORIZATION,
        request_data=request_data,
    )

    result = await orchestrator.execute(context)

    assert result.success is False
    assert any(err.get("error") == "AUTH_SCOPE_REQUIRED" for err in result.errors)


@pytest.mark.asyncio
async def test_missing_authorized_person_fails():
    orchestrator = UC04AuthorizationWorkflow()
    request_data = {
        "registration_id": "REG-2025-000777",
        "authorization_method": "POWER_OF_ATTORNEY",
        "authorization_scope": ["SUBMIT_APPLICATIONS"],
    }
    context = UC04WorkflowContext(
        workflow_id="wf-uc04-4",
        workflow_type=WorkflowType.AUTHORIZATION,
        request_data=request_data,
    )

    result = await orchestrator.execute(context)

    assert result.success is False
    assert any(err.get("error") == "AUTHORIZED_PERSON_REQUIRED" for err in result.errors)


@pytest.mark.asyncio
async def test_apply_state_transition_sets_authorized_state():
    orchestrator = UC04AuthorizationWorkflow()
    request_data = {
        "registration_id": "REG-2025-000666",
        "authorization_method": "POWER_OF_ATTORNEY",
        "authorized_person": "CITIZEN-456",
        "authorization_scope": ["RECEIVE_LICENSES"],
    }
    context = UC04WorkflowContext(
        workflow_id="wf-uc04-5",
        workflow_type=WorkflowType.AUTHORIZATION,
        request_data=request_data,
    )

    result = await orchestrator.execute(context)

    assert result.success is True
    assert context.current_state == BusinessState.AUTHORIZED
    assert result.response["state"] == BusinessState.AUTHORIZED.value


# =============== NEGATIVE & EDGE CASES (Step 3) ===============


@pytest.mark.asyncio
async def test_invalid_authorization_method():
    """Test that invalid authorization method is rejected."""
    orchestrator = UC04AuthorizationWorkflow()
    request_data = {
        "registration_id": "REG-2025-000100",
        "authorization_method": "INVALID_METHOD",
        "authorized_person": "CITIZEN-999",
        "authorization_scope": ["SUBMIT_APPLICATIONS"],
    }
    context = UC04WorkflowContext(
        workflow_id="wf-uc04-neg1",
        workflow_type=WorkflowType.AUTHORIZATION,
        request_data=request_data,
    )

    result = await orchestrator.execute(context)

    assert result.success is False
    assert any(err.get("error") == "INVALID_AUTH_METHOD" for err in result.errors)


@pytest.mark.asyncio
async def test_invalid_person_id_format():
    """Test that authorized_person without CITIZEN- prefix is rejected."""
    orchestrator = UC04AuthorizationWorkflow()
    request_data = {
        "registration_id": "REG-2025-000200",
        "authorization_method": "BOARD_RESOLUTION",
        "authorized_person": "INVALID-123",
        "authorization_scope": ["SIGN_CONTRACTS"],
    }
    context = UC04WorkflowContext(
        workflow_id="wf-uc04-neg2",
        workflow_type=WorkflowType.AUTHORIZATION,
        request_data=request_data,
    )

    result = await orchestrator.execute(context)

    assert result.success is False
    assert any(err.get("error") == "INVALID_PERSON_ID_FORMAT" for err in result.errors)


@pytest.mark.asyncio
async def test_excessive_scope_count():
    """Test that more than MAX_AUTHORIZATION_SCOPE_COUNT scopes are rejected."""
    orchestrator = UC04AuthorizationWorkflow()
    request_data = {
        "registration_id": "REG-2025-000300",
        "authorization_method": "SHAREHOLDER_RESOLUTION",
        "authorized_person": "CITIZEN-777",
        "authorization_scope": [
            "SUBMIT_APPLICATIONS",
            "RECEIVE_LICENSES",
            "MODIFY_REGISTRATIONS",
            "SIGN_CONTRACTS",
            "REPRESENT_AUTHORITY",
            "FINANCIAL_TRANSACTIONS",
            "EXTRA_SCOPE",  # 7th scope (exceeds max of 6)
        ],
    }
    context = UC04WorkflowContext(
        workflow_id="wf-uc04-neg3",
        workflow_type=WorkflowType.AUTHORIZATION,
        request_data=request_data,
    )

    result = await orchestrator.execute(context)

    assert result.success is False
    assert any(err.get("error") == "EXCESSIVE_SCOPE_COUNT" for err in result.errors)


@pytest.mark.asyncio
async def test_invalid_scope_values():
    """Test that invalid scope values are rejected."""
    orchestrator = UC04AuthorizationWorkflow()
    request_data = {
        "registration_id": "REG-2025-000400",
        "authorization_method": "LEGAL_REPRESENTATIVE_DELEGATION",
        "authorized_person": "CITIZEN-555",
        "authorization_scope": ["SUBMIT_APPLICATIONS", "INVALID_SCOPE", "ANOTHER_INVALID"],
    }
    context = UC04WorkflowContext(
        workflow_id="wf-uc04-neg4",
        workflow_type=WorkflowType.AUTHORIZATION,
        request_data=request_data,
    )

    result = await orchestrator.execute(context)

    assert result.success is False
    assert any(err.get("error") == "INVALID_SCOPE_VALUES" for err in result.errors)
    error = next((e for e in result.errors if e.get("error") == "INVALID_SCOPE_VALUES"), None)
    assert error is not None
    assert "INVALID_SCOPE" in error["details"]["invalid_scopes"]
    assert "ANOTHER_INVALID" in error["details"]["invalid_scopes"]


@pytest.mark.asyncio
async def test_missing_authorization_method():
    """Test that missing authorization_method is rejected."""
    orchestrator = UC04AuthorizationWorkflow()
    request_data = {
        "registration_id": "REG-2025-000500",
        "authorized_person": "CITIZEN-888",
        "authorization_scope": ["RECEIVE_LICENSES"],
    }
    context = UC04WorkflowContext(
        workflow_id="wf-uc04-neg5",
        workflow_type=WorkflowType.AUTHORIZATION,
        request_data=request_data,
    )

    result = await orchestrator.execute(context)

    assert result.success is False
    assert any(err.get("error") == "AUTH_METHOD_REQUIRED" for err in result.errors)


@pytest.mark.asyncio
async def test_empty_authorization_scope():
    """Test that empty authorization_scope list is rejected."""
    orchestrator = UC04AuthorizationWorkflow()
    request_data = {
        "registration_id": "REG-2025-000600",
        "authorization_method": "POWER_OF_ATTORNEY",
        "authorized_person": "CITIZEN-111",
        "authorization_scope": [],
    }
    context = UC04WorkflowContext(
        workflow_id="wf-uc04-neg6",
        workflow_type=WorkflowType.AUTHORIZATION,
        request_data=request_data,
    )

    result = await orchestrator.execute(context)

    assert result.success is False
    assert any(err.get("error") == "AUTH_SCOPE_REQUIRED" for err in result.errors)


@pytest.mark.asyncio
async def test_registration_id_not_found():
    """Test that non-existent registration_id format is rejected."""
    orchestrator = UC04AuthorizationWorkflow()
    request_data = {
        "registration_id": "INVALID-ID-FORMAT",
        "authorization_method": "BOARD_RESOLUTION",
        "authorized_person": "CITIZEN-222",
        "authorization_scope": ["SIGN_CONTRACTS"],
    }
    context = UC04WorkflowContext(
        workflow_id="wf-uc04-neg7",
        workflow_type=WorkflowType.AUTHORIZATION,
        request_data=request_data,
    )

    result = await orchestrator.execute(context)

    assert result.success is False
    assert any(err.get("error") == "REGISTRATION_NOT_FOUND" for err in result.errors)


# =============== ADVANCED NEGATIVE/EDGE/ABUSE SCENARIOS (Phase 4D-3.3) ===============


@pytest.mark.asyncio
async def test_excessive_delegation_depth():
    """Test that delegation depth exceeding maximum is rejected."""
    orchestrator = UC04AuthorizationWorkflow()
    request_data = {
        "registration_id": "REG-2025-001001",
        "authorization_method": "LEGAL_REPRESENTATIVE_DELEGATION",
        "authorized_person": "CITIZEN-300",
        "authorization_scope": ["SUBMIT_APPLICATIONS"],
        "delegation_depth": 5,  # Exceeds MAX_DELEGATION_DEPTH (2)
    }
    context = UC04WorkflowContext(
        workflow_id="wf-uc04-abuse1",
        workflow_type=WorkflowType.AUTHORIZATION,
        request_data=request_data,
    )

    result = await orchestrator.execute(context)

    assert result.success is False
    assert any(err.get("error") == "EXCESSIVE_DELEGATION_DEPTH" for err in result.errors)


@pytest.mark.asyncio
async def test_negative_delegation_depth():
    """Test that negative delegation depth is rejected."""
    orchestrator = UC04AuthorizationWorkflow()
    request_data = {
        "registration_id": "REG-2025-001002",
        "authorization_method": "POWER_OF_ATTORNEY",
        "authorized_person": "CITIZEN-301",
        "authorization_scope": ["RECEIVE_LICENSES"],
        "delegation_depth": -1,
    }
    context = UC04WorkflowContext(
        workflow_id="wf-uc04-abuse2",
        workflow_type=WorkflowType.AUTHORIZATION,
        request_data=request_data,
    )

    result = await orchestrator.execute(context)

    assert result.success is False
    assert any(err.get("error") == "INVALID_DELEGATION_DEPTH" for err in result.errors)


@pytest.mark.asyncio
async def test_insufficient_validity_period():
    """Test that validity period less than minimum is rejected."""
    orchestrator = UC04AuthorizationWorkflow()
    request_data = {
        "registration_id": "REG-2025-001003",
        "authorization_method": "BOARD_RESOLUTION",
        "authorized_person": "CITIZEN-302",
        "authorization_scope": ["SIGN_CONTRACTS"],
        "validity_days": 0,  # Less than MIN_VALIDITY_DAYS (1)
    }
    context = UC04WorkflowContext(
        workflow_id="wf-uc04-abuse3",
        workflow_type=WorkflowType.AUTHORIZATION,
        request_data=request_data,
    )

    result = await orchestrator.execute(context)

    assert result.success is False
    assert any(err.get("error") == "INSUFFICIENT_VALIDITY_PERIOD" for err in result.errors)


@pytest.mark.asyncio
async def test_excessive_validity_period():
    """Test that validity period exceeding maximum is rejected (abuse attempt)."""
    orchestrator = UC04AuthorizationWorkflow()
    request_data = {
        "registration_id": "REG-2025-001004",
        "authorization_method": "SHAREHOLDER_RESOLUTION",
        "authorized_person": "CITIZEN-303",
        "authorization_scope": ["FINANCIAL_TRANSACTIONS"],
        "validity_days": 1000,  # Exceeds MAX_VALIDITY_DAYS (730)
    }
    context = UC04WorkflowContext(
        workflow_id="wf-uc04-abuse4",
        workflow_type=WorkflowType.AUTHORIZATION,
        request_data=request_data,
    )

    result = await orchestrator.execute(context)

    assert result.success is False
    assert any(err.get("error") == "EXCESSIVE_VALIDITY_PERIOD" for err in result.errors)


@pytest.mark.asyncio
async def test_scope_conflict_financial_and_contracts():
    """Test that mutually exclusive scopes (FINANCIAL_TRANSACTIONS + SIGN_CONTRACTS) are rejected."""
    orchestrator = UC04AuthorizationWorkflow()
    request_data = {
        "registration_id": "REG-2025-001005",
        "authorization_method": "POWER_OF_ATTORNEY",
        "authorized_person": "CITIZEN-304",
        "authorization_scope": ["FINANCIAL_TRANSACTIONS", "SIGN_CONTRACTS"],  # Conflict!
    }
    context = UC04WorkflowContext(
        workflow_id="wf-uc04-abuse5",
        workflow_type=WorkflowType.AUTHORIZATION,
        request_data=request_data,
    )

    result = await orchestrator.execute(context)

    assert result.success is False
    assert any(err.get("error") == "SCOPE_CONFLICT_DETECTED" for err in result.errors)
    error = next((e for e in result.errors if e.get("error") == "SCOPE_CONFLICT_DETECTED"), None)
    assert error is not None
    assert "FINANCIAL_TRANSACTIONS" in error["details"]["conflicting_scopes"]
    assert "SIGN_CONTRACTS" in error["details"]["conflicting_scopes"]


@pytest.mark.asyncio
async def test_malformed_authorization_id_prefix():
    """Test that authorization ID generation follows correct format."""
    orchestrator = UC04AuthorizationWorkflow()
    request_data = {
        "registration_id": "REG-2025-001006",
        "authorization_method": "BOARD_RESOLUTION",
        "authorized_person": "CITIZEN-305",
        "authorization_scope": ["SUBMIT_APPLICATIONS"],
    }
    context = UC04WorkflowContext(
        workflow_id="wf-uc04-edge1",
        workflow_type=WorkflowType.AUTHORIZATION,
        request_data=request_data,
    )

    result = await orchestrator.execute(context)

    assert result.success is True
    assert result.response["authorization_id"].startswith("AUTH-")
    # Verify format: AUTH-{YEAR}-{SEQUENCE}
    auth_id_parts = result.response["authorization_id"].split("-")
    assert len(auth_id_parts) == 3
    assert auth_id_parts[0] == "AUTH"
    assert len(auth_id_parts[1]) == 4  # Year
    assert len(auth_id_parts[2]) == 6  # Sequence (6 digits)


@pytest.mark.asyncio
async def test_privilege_escalation_attempt():
    """Test that attempting all scopes at once (privilege escalation) is rejected."""
    orchestrator = UC04AuthorizationWorkflow()
    request_data = {
        "registration_id": "REG-2025-001007",
        "authorization_method": "POWER_OF_ATTORNEY",
        "authorized_person": "CITIZEN-306",
        "authorization_scope": [
            "SUBMIT_APPLICATIONS",
            "RECEIVE_LICENSES",
            "MODIFY_REGISTRATIONS",
            "SIGN_CONTRACTS",
            "REPRESENT_AUTHORITY",
            "FINANCIAL_TRANSACTIONS",
            "EXTRA_SCOPE_1",  # 7 scopes
        ],
    }
    context = UC04WorkflowContext(
        workflow_id="wf-uc04-abuse6",
        workflow_type=WorkflowType.AUTHORIZATION,
        request_data=request_data,
    )

    result = await orchestrator.execute(context)

    # Should fail due to excessive scope count OR invalid scope
    assert result.success is False
    assert any(
        err.get("error") in ["EXCESSIVE_SCOPE_COUNT", "INVALID_SCOPE_VALUES"]
        for err in result.errors
    )


@pytest.mark.asyncio
async def test_custom_validity_period_applied():
    """Test that custom validity period is correctly applied to expiry calculation."""
    orchestrator = UC04AuthorizationWorkflow()
    request_data = {
        "registration_id": "REG-2025-001008",
        "authorization_method": "SHAREHOLDER_RESOLUTION",
        "authorized_person": "CITIZEN-307",
        "authorization_scope": ["SUBMIT_APPLICATIONS"],
        "validity_days": 90,  # Custom 90-day validity
    }
    context = UC04WorkflowContext(
        workflow_id="wf-uc04-edge2",
        workflow_type=WorkflowType.AUTHORIZATION,
        request_data=request_data,
    )

    result = await orchestrator.execute(context)

    assert result.success is True
    assert result.response["validity_days"] == 90
    # Verify expiry_at reflects custom period (not default 365 days)
    issued_at = datetime.fromisoformat(result.response["issued_at"])
    expiry_at = datetime.fromisoformat(result.response["expiry_at"])
    delta = (expiry_at - issued_at).days
    assert delta == 90

