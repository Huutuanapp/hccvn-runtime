# ============================================
# File: hccvn-runtime/services/business-licensing-service/tests/test_uc02_workflow.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pytest, datetime, unittest.mock, uuid, app.services.workflows.uc02_amendment_workflow, app.services.workflows.models, app.services.workflows.state_machine, app.schemas.contracts_uc02_ext
# Imports (VI): pytest, datetime, unittest.mock, uuid, app.services.workflows.uc02_amendment_workflow, app.services.workflows.models, app.services.workflows.state_machine, app.schemas.contracts_uc02_ext
# Functions (EN): workflow, basic_context, electronic_context, owner_change_context, business_line_context
# Functions (VI): workflow, basic_context, electronic_context, owner_change_context, business_line_context
# Classes (EN): TestValidateRequest, TestValidateRegistrationExists, TestValidateStateTransition, TestValidateElectronicAuth, TestValidateBeneficialOwners, TestValidateBusinessLines, TestCreateAmendmentRecord, TestPersistWorkflowState, TestFullWorkflowExecution, TestErrorHandling, TestHelperMethods, TestConditionalSteps, TestStateManagement
# Classes (VI): TestValidateRequest, TestValidateRegistrationExists, TestValidateStateTransition, TestValidateElectronicAuth, TestValidateBeneficialOwners, TestValidateBusinessLines, TestCreateAmendmentRecord, TestPersistWorkflowState, TestFullWorkflowExecution, TestErrorHandling, TestHelperMethods, TestConditionalSteps, TestStateManagement
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/tests/test_uc02_workflow.py
Purpose: Unit tests for UC-02 Amendment workflow orchestrator
EN: Validates UC-02 workflow steps and state transitions
VI: Xác thực các bước quy trình UC-02 và chuyển đổi trạng thái

PHASE 4.B - UC-02 WORKFLOW TESTS:
- Test each workflow step independently
- Test full workflow execution (happy path)
- Test validation failures at each step
- Test conditional step skipping
- Test state transitions
- Test workflow state persistence
"""

import pytest
from datetime import datetime
from unittest.mock import Mock, patch
import uuid

from app.services.workflows.uc02_amendment_workflow import (
    UC02AmendmentWorkflow,
    UC02WorkflowContext
)
from app.services.workflows.models import WorkflowType, StepResult
from app.services.workflows.state_machine import BusinessState
from app.schemas.contracts_uc02_ext import AmendmentType


@pytest.fixture
def workflow():
    """Fixture: UC02 workflow orchestrator"""
    return UC02AmendmentWorkflow()


@pytest.fixture
def basic_context():
    """Fixture: Basic UC-02 workflow context"""
    return UC02WorkflowContext(
        workflow_id=str(uuid.uuid4()),
        workflow_type=WorkflowType.AMENDMENT,
        registration_id="REG-2025-001234",
        amendment_type=AmendmentType.GENERAL_INFO,
        change_date="2025-06-15",
        changes={"business_name": "New Name Ltd"},
        request_data={
            "submitted_by": "123456789012",
            "submitted_by_name": "Nguyen Van A",
            "submitted_by_dob": "1990-01-01"
        }
    )


@pytest.fixture
def electronic_context(basic_context):
    """Fixture: Context with electronic submission"""
    basic_context.is_electronic_submission = True
    basic_context.request_data["authentication_data"] = {
        "authentication_method": "OTP",
        "authentication_token": "test_token"
    }
    return basic_context


@pytest.fixture
def owner_change_context(basic_context):
    """Fixture: Context with beneficial owner changes"""
    basic_context.amendment_type = AmendmentType.OWNER_CHANGE
    basic_context.has_beneficial_owners_update = True
    basic_context.request_data["beneficial_owners_updated"] = [
        {
            "citizen_id": "223456789012",
            "full_name": "Tran Thi B",
            "date_of_birth": "1992-05-15",
            "nationality": "VNM",
            "residential_address": "456 Nguyen Hue, Hanoi",
            "ownership_percentage": 60.00,
            "control_method": "EQUITY"
        }
    ]
    return basic_context


@pytest.fixture
def business_line_context(basic_context):
    """Fixture: Context with business line changes"""
    basic_context.amendment_type = AmendmentType.BUSINESS_LINE_CHANGE
    basic_context.has_business_lines_update = True
    basic_context.request_data["business_lines"] = [
        {
            "business_line_code": "6201",
            "business_line_name": "Software Development",
            "is_primary": True
        }
    ]
    return basic_context


# ========================================================================
# TEST INDIVIDUAL STEPS
# ========================================================================

class TestValidateRequest:
    """Test Step 1: VALIDATE_REQUEST"""
    
    @pytest.mark.asyncio
    async def test_validate_request_success(self, workflow, basic_context):
        """Valid request should pass"""
        result = await workflow.validate_request(basic_context)
        
        assert result.success is True
        assert result.skipped is False
        assert "registration_id" in result.data
        assert result.data["registration_id"] == "REG-2025-001234"


class TestValidateRegistrationExists:
    """Test Step 2: VALIDATE_REGISTRATION_EXISTS"""
    
    @pytest.mark.asyncio
    async def test_valid_registration_id(self, workflow, basic_context):
        """Valid registration ID format should pass"""
        result = await workflow.validate_registration_exists(basic_context)
        
        assert result.success is True
        assert result.data["registration_exists"] is True
    
    @pytest.mark.asyncio
    async def test_invalid_registration_id_format(self, workflow, basic_context):
        """Invalid registration ID format should fail"""
        basic_context.registration_id = "INVALID-123"
        result = await workflow.validate_registration_exists(basic_context)
        
        assert result.success is False
        assert len(result.errors) == 1
        assert result.errors[0]["error"] == "REGISTRATION_NOT_FOUND"
    
    @pytest.mark.asyncio
    async def test_missing_registration_id(self, workflow, basic_context):
        """Missing registration ID should fail"""
        basic_context.registration_id = ""
        result = await workflow.validate_registration_exists(basic_context)
        
        assert result.success is False
        assert result.errors[0]["error"] == "REGISTRATION_NOT_FOUND"


class TestValidateStateTransition:
    """Test Step 3: VALIDATE_STATE_TRANSITION"""
    
    @pytest.mark.asyncio
    async def test_valid_registered_to_amending(self, workflow, basic_context):
        """REGISTERED → AMENDING should be valid"""
        result = await workflow.validate_state_transition_step(basic_context)
        
        assert result.success is True
        assert result.data["state_transition_valid"] is True
        assert result.data["from_state"] == "REGISTERED"
        assert result.data["to_state"] == "AMENDING"
        assert basic_context.current_state == BusinessState.AMENDING


class TestValidateElectronicAuth:
    """Test Step 4: VALIDATE_ELECTRONIC_AUTH"""
    
    @pytest.mark.asyncio
    async def test_skip_for_paper_submission(self, workflow, basic_context):
        """Paper submission should skip electronic auth"""
        basic_context.is_electronic_submission = False
        result = await workflow.validate_electronic_auth(basic_context)
        
        assert result.success is True
        assert result.skipped is True
    
    @pytest.mark.asyncio
    async def test_electronic_submission_validation(self, workflow, electronic_context):
        """Electronic submission should validate (mock validator)"""
        with patch('app.services.workflows.uc02_amendment_workflow.ElectronicAuthenticationValidator') as MockValidator:
            mock_instance = MockValidator.return_value
            mock_instance.validate.return_value = {
                "valid": True,
                "error_code": None,
                "message": "Authentication successful"
            }
            
            result = await workflow.validate_electronic_auth(electronic_context)
            
            assert result.success is True
            assert result.data["electronic_auth_validated"] is True


class TestValidateBeneficialOwners:
    """Test Step 5: VALIDATE_BENEFICIAL_OWNERS"""
    
    @pytest.mark.asyncio
    async def test_skip_when_no_owner_changes(self, workflow, basic_context):
        """Should skip if no beneficial owner updates"""
        basic_context.has_beneficial_owners_update = False
        result = await workflow.validate_beneficial_owners(basic_context)
        
        assert result.success is True
        assert result.skipped is True
    
    @pytest.mark.asyncio
    async def test_validate_beneficial_owners_success(self, workflow, owner_change_context):
        """Valid beneficial owners should pass (mock validator)"""
        with patch('app.services.workflows.uc02_amendment_workflow.BeneficialOwnerValidator') as MockValidator:
            mock_instance = MockValidator.return_value
            mock_instance.validate.return_value = {
                "valid": True,
                "error_code": None,
                "message": "Beneficial owners validated"
            }
            
            result = await workflow.validate_beneficial_owners(owner_change_context)
            
            assert result.success is True
            assert result.data["beneficial_owners_validated"] is True
            assert result.data["count"] == 1


class TestValidateBusinessLines:
    """Test Step 6: VALIDATE_BUSINESS_LINES"""
    
    @pytest.mark.asyncio
    async def test_skip_when_no_business_line_changes(self, workflow, basic_context):
        """Should skip if no business line updates"""
        basic_context.has_business_lines_update = False
        result = await workflow.validate_business_lines(basic_context)
        
        assert result.success is True
        assert result.skipped is True
    
    @pytest.mark.asyncio
    async def test_validate_business_lines_success(self, workflow, business_line_context):
        """Valid business lines should pass (mock validator)"""
        with patch('app.services.workflows.uc02_amendment_workflow.BusinessLineValidator') as MockValidator:
            mock_instance = MockValidator.return_value
            mock_instance.validate.return_value = {
                "valid": True,
                "error_code": None,
                "message": "Business lines validated",
                "has_level_3_legacy": False
            }
            
            result = await workflow.validate_business_lines(business_line_context)
            
            assert result.success is True
            assert result.data["business_lines_validated"] is True
            assert result.data["count"] == 1


class TestCreateAmendmentRecord:
    """Test Step 7: CREATE_AMENDMENT_RECORD"""
    
    @pytest.mark.asyncio
    async def test_create_amendment_record(self, workflow, basic_context):
        """Should create amendment record with generated ID"""
        result = await workflow.create_amendment_record(basic_context)
        
        assert result.success is True
        assert basic_context.amendment_id is not None
        assert basic_context.amendment_id.startswith("AMD-")
        assert basic_context.current_state == BusinessState.AMENDING
        assert "submitted_at" in basic_context.response_data
        assert "review_deadline" in basic_context.response_data


class TestPersistWorkflowState:
    """Test Step 8: PERSIST_WORKFLOW_STATE"""
    
    @pytest.mark.asyncio
    async def test_persist_workflow_state(self, workflow, basic_context):
        """Should persist workflow state to store"""
        from app.services.workflows.models import WorkflowState
        
        workflow_state = WorkflowState(
            workflow_id=basic_context.workflow_id,
            registration_id=basic_context.registration_id,
            workflow_type=WorkflowType.AMENDMENT,
            current_state=BusinessState.AMENDING
        )
        
        result = await workflow.persist_workflow_state_step(basic_context, workflow_state)
        
        assert result.success is True
        assert "workflow_id" in result.data
        
        # Verify state was persisted
        retrieved = workflow.store.get(basic_context.workflow_id)
        assert retrieved is not None
        assert retrieved.workflow_type == WorkflowType.AMENDMENT


# ========================================================================
# TEST FULL WORKFLOW EXECUTION
# ========================================================================

class TestFullWorkflowExecution:
    """Test complete workflow execution"""
    
    @pytest.mark.asyncio
    async def test_general_info_amendment_happy_path(self, workflow, basic_context):
        """Complete GENERAL_INFO amendment workflow (paper submission)"""
        with patch.object(workflow.store, 'save') as mock_save:
            result = await workflow.execute(basic_context)
            
            assert result.success is True
            assert result.response is not None
            assert result.response.amendment_id.startswith("AMD-")
            assert result.response.validation_passed is True
            assert result.response.status == "AMENDING"
            assert result.registration_id == "REG-2025-001234"
            
            # Verify workflow state was saved
            assert mock_save.called
    
    @pytest.mark.asyncio
    async def test_owner_change_with_validation(self, workflow, owner_change_context):
        """Complete OWNER_CHANGE amendment with beneficial owner validation"""
        with patch('app.services.workflows.uc02_amendment_workflow.BeneficialOwnerValidator') as MockValidator:
            mock_instance = MockValidator.return_value
            mock_instance.validate.return_value = {
                "valid": True,
                "error_code": None,
                "message": "Validated"
            }
            
            with patch.object(workflow.store, 'save'):
                result = await workflow.execute(owner_change_context)
                
                assert result.success is True
                assert result.response.amendment_id.startswith("AMD-")
                assert "VALIDATE_BENEFICIAL_OWNERS" in owner_change_context.completed_steps
    
    @pytest.mark.asyncio
    async def test_business_line_change_with_validation(self, workflow, business_line_context):
        """Complete BUSINESS_LINE_CHANGE amendment"""
        with patch('app.services.workflows.uc02_amendment_workflow.BusinessLineValidator') as MockValidator:
            mock_instance = MockValidator.return_value
            mock_instance.validate.return_value = {
                "valid": True,
                "error_code": None,
                "message": "Validated",
                "has_level_3_legacy": False
            }
            
            with patch.object(workflow.store, 'save'):
                result = await workflow.execute(business_line_context)
                
                assert result.success is True
                assert "VALIDATE_BUSINESS_LINES" in business_line_context.completed_steps
    
    @pytest.mark.asyncio
    async def test_electronic_submission_with_auth(self, workflow, electronic_context):
        """Complete amendment with electronic authentication"""
        with patch('app.services.workflows.uc02_amendment_workflow.ElectronicAuthenticationValidator') as MockValidator:
            mock_instance = MockValidator.return_value
            mock_instance.validate.return_value = {
                "valid": True,
                "error_code": None,
                "message": "Authenticated"
            }
            
            with patch.object(workflow.store, 'save'):
                result = await workflow.execute(electronic_context)
                
                assert result.success is True
                assert "VALIDATE_ELECTRONIC_AUTH" in electronic_context.completed_steps


# ========================================================================
# TEST ERROR HANDLING
# ========================================================================

class TestErrorHandling:
    """Test error scenarios"""
    
    @pytest.mark.asyncio
    async def test_invalid_registration_id_fails_workflow(self, workflow, basic_context):
        """Invalid registration ID should fail workflow early"""
        basic_context.registration_id = "INVALID"
        
        result = await workflow.execute(basic_context)
        
        assert result.success is False
        assert len(result.errors) > 0
        assert result.errors[0]["error"] == "REGISTRATION_NOT_FOUND"
    
    @pytest.mark.asyncio
    async def test_beneficial_owner_validation_failure(self, workflow, owner_change_context):
        """Beneficial owner validation failure should stop workflow"""
        with patch('app.services.workflows.uc02_amendment_workflow.BeneficialOwnerValidator') as MockValidator:
            mock_instance = MockValidator.return_value
            mock_instance.validate.return_value = {
                "valid": False,
                "error_code": "VAL_BENEFICIAL_OWNER_INVALID",
                "message": "Total ownership exceeds 100%"
            }
            
            result = await workflow.execute(owner_change_context)
            
            assert result.success is False
            assert len(result.errors) > 0
            assert result.errors[0]["error"] == "VAL_BENEFICIAL_OWNER_INVALID"
    
    @pytest.mark.asyncio
    async def test_business_line_validation_failure(self, workflow, business_line_context):
        """Business line validation failure should stop workflow"""
        with patch('app.services.workflows.uc02_amendment_workflow.BusinessLineValidator') as MockValidator:
            mock_instance = MockValidator.return_value
            mock_instance.validate.return_value = {
                "valid": False,
                "error_code": "VAL_BUSINESS_LINE_INVALID",
                "message": "Invalid business line code"
            }
            
            result = await workflow.execute(business_line_context)
            
            assert result.success is False
            assert result.errors[0]["error"] == "VAL_BUSINESS_LINE_INVALID"


# ========================================================================
# TEST HELPER METHODS
# ========================================================================

class TestHelperMethods:
    """Test helper utility methods"""
    
    def test_generate_amendment_id_format(self, workflow):
        """Amendment ID should have correct format"""
        amendment_id = workflow.generate_amendment_id()
        
        assert amendment_id.startswith("AMD-")
        assert len(amendment_id) == 15  # AMD-YYYY-NNNNNN (e.g., AMD-2026-000001 = 15 chars)
        assert amendment_id[4:8].isdigit()  # Year
        assert amendment_id[9:15].isdigit()  # Sequence
    
    def test_calculate_review_deadline(self, workflow):
        """Review deadline should be calculated"""
        deadline = workflow.calculate_review_deadline()
        
        assert deadline is not None
        # Should be ISO 8601 format
        datetime.fromisoformat(deadline.replace('Z', '+00:00').replace('+00:00', ''))


# ========================================================================
# TEST CONDITIONAL LOGIC
# ========================================================================

class TestConditionalSteps:
    """Test conditional step execution"""
    
    @pytest.mark.asyncio
    async def test_paper_submission_skips_electronic_auth(self, workflow, basic_context):
        """Paper submission should not execute electronic auth step"""
        basic_context.is_electronic_submission = False
        
        with patch.object(workflow.store, 'save'):
            result = await workflow.execute(basic_context)
            
            assert result.success is True
            assert "VALIDATE_ELECTRONIC_AUTH" not in basic_context.completed_steps
    
    @pytest.mark.asyncio
    async def test_general_info_skips_beneficial_owners(self, workflow, basic_context):
        """GENERAL_INFO amendment should not validate beneficial owners"""
        basic_context.amendment_type = AmendmentType.GENERAL_INFO
        basic_context.has_beneficial_owners_update = False
        
        with patch.object(workflow.store, 'save'):
            result = await workflow.execute(basic_context)
            
            assert result.success is True
            assert "VALIDATE_BENEFICIAL_OWNERS" not in basic_context.completed_steps
    
    @pytest.mark.asyncio
    async def test_non_business_line_skips_business_line_validation(self, workflow, basic_context):
        """Non-BUSINESS_LINE_CHANGE should not validate business lines"""
        basic_context.amendment_type = AmendmentType.GENERAL_INFO
        basic_context.has_business_lines_update = False
        
        with patch.object(workflow.store, 'save'):
            result = await workflow.execute(basic_context)
            
            assert result.success is True
            assert "VALIDATE_BUSINESS_LINES" not in basic_context.completed_steps


# ========================================================================
# TEST STATE MANAGEMENT
# ========================================================================

class TestStateManagement:
    """Test workflow state tracking"""
    
    @pytest.mark.asyncio
    async def test_completed_steps_tracked(self, workflow, basic_context):
        """Completed steps should be tracked in context"""
        with patch.object(workflow.store, 'save'):
            result = await workflow.execute(basic_context)
            
            assert result.success is True
            assert "VALIDATE_REQUEST" in basic_context.completed_steps
            assert "VALIDATE_REGISTRATION_EXISTS" in basic_context.completed_steps
            assert "CREATE_AMENDMENT_RECORD" in basic_context.completed_steps
    
    @pytest.mark.asyncio
    async def test_workflow_state_persisted(self, workflow, basic_context):
        """Workflow state should be persisted to store"""
        with patch.object(workflow.store, 'save') as mock_save:
            result = await workflow.execute(basic_context)
            
            assert result.success is True
            assert mock_save.called
            
            # Check saved workflow state
            saved_state = mock_save.call_args[0][0]
            assert saved_state.workflow_type == WorkflowType.AMENDMENT
            assert saved_state.current_state == BusinessState.AMENDING


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
