# ============================================
# File: hccvn-runtime/services/business-licensing-service/tests/test_audit_trace.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pytest, json, hashlib, datetime, pathlib, tempfile, shutil, app.services.ai.audit_trace
# Imports (VI): pytest, json, hashlib, datetime, pathlib, tempfile, shutil, app.services.ai.audit_trace
# Functions (EN): temp_log_dir, audit_logger, sample_trace
# Functions (VI): temp_log_dir, audit_logger, sample_trace
# Classes (EN): TestDecisionTraceImmutability, TestDecisionTraceSerialization, TestDecisionTraceIntegrity, TestAuditLoggerAppendOnly, TestAuditLoggerRetrieval, TestAuditLoggerIntegrityVerification, TestGlobalAuditLogger, TestAuditTraceIntegration, TestAuditTraceEdgeCases
# Classes (VI): TestDecisionTraceImmutability, TestDecisionTraceSerialization, TestDecisionTraceIntegrity, TestAuditLoggerAppendOnly, TestAuditLoggerRetrieval, TestAuditLoggerIntegrityVerification, TestGlobalAuditLogger, TestAuditTraceIntegration, TestAuditTraceEdgeCases
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/tests/test_audit_trace.py
Purpose: Comprehensive tests for DecisionTrace and AuditLogger
EN: Tests for immutable decision traces and append-only audit logging
VI: Kiểm thử cho trace quyết định bất biến và ghi nhật ký kiểm toán chỉ-thêm

PHASE 5.3 - DECISION TRACE & LEGAL AUDIT LOG:
- Test DecisionTrace immutability
- Test AuditLogger append-only behavior
- Test trace integrity verification
- Test integration with FlowRouter
"""

import pytest
import json
import hashlib
from datetime import datetime, timedelta, timezone
from pathlib import Path
import tempfile
import shutil

from app.services.ai.audit_trace import (
    DecisionTrace,
    AuditLogger,
    get_audit_logger,
    reset_audit_logger,
)


# ============================================================================
# TEST FIXTURES
# ============================================================================

@pytest.fixture
def temp_log_dir():
    """Create temporary log directory for testing"""
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    shutil.rmtree(temp_dir)


@pytest.fixture
def audit_logger(temp_log_dir):
    """Create AuditLogger with temporary directory"""
    reset_audit_logger()
    logger = AuditLogger(log_dir=temp_log_dir)
    return logger


@pytest.fixture
def sample_trace():
    """Create sample DecisionTrace for testing"""
    return DecisionTrace.create(
        uc_type="UC-01",
        rule_version="2.0.0",
        confidence_score=0.95,
        confidence_band="HIGH",
        decision_action="AUTO",
        detected_fields={"registration_id": "missing"},
        reasons=["registration_id is absent → New business registration"],
        user_override=False,
        override_reason=None,
        request_metadata={"has_registration_id": False, "request_keys": ["name", "address"]}
    )


# ============================================================================
# TEST DECISION TRACE - IMMUTABILITY
# ============================================================================

class TestDecisionTraceImmutability:
    """Test DecisionTrace immutability and frozen behavior"""
    
    def test_trace_is_frozen(self, sample_trace):
        """Test that DecisionTrace is immutable (frozen)"""
        # EN: Attempt to modify frozen dataclass should raise FrozenInstanceError
        # VI: Cố gắng sửa đổi dataclass đóng băng nên gây ra FrozenInstanceError
        
        with pytest.raises(Exception):  # dataclasses.FrozenInstanceError
            sample_trace.uc_type = "UC-02"
    
    def test_trace_has_unique_id(self):
        """Test each trace gets unique UUID"""
        trace1 = DecisionTrace.create(
            uc_type="UC-01",
            rule_version="2.0.0",
            confidence_score=0.95,
            confidence_band="HIGH",
            decision_action="AUTO",
            detected_fields={},
            reasons=["test"],
        )
        
        trace2 = DecisionTrace.create(
            uc_type="UC-01",
            rule_version="2.0.0",
            confidence_score=0.95,
            confidence_band="HIGH",
            decision_action="AUTO",
            detected_fields={},
            reasons=["test"],
        )
        
        assert trace1.trace_id != trace2.trace_id
        assert len(trace1.trace_id) == 36  # UUID format
    
    def test_trace_has_timestamp(self, sample_trace):
        """Test trace includes automatic timestamp"""
        assert isinstance(sample_trace.timestamp, datetime)
        # Should be recent (within last minute)
        age = datetime.now(timezone.utc) - sample_trace.timestamp
        assert age.total_seconds() < 60


# ============================================================================
# TEST DECISION TRACE - SERIALIZATION
# ============================================================================

class TestDecisionTraceSerialization:
    """Test DecisionTrace serialization to dict and JSON"""
    
    def test_to_dict_conversion(self, sample_trace):
        """Test conversion to dictionary"""
        trace_dict = sample_trace.to_dict()
        
        assert isinstance(trace_dict, dict)
        assert trace_dict["trace_id"] == sample_trace.trace_id
        assert trace_dict["uc_type"] == "UC-01"
        assert trace_dict["rule_version"] == "2.0.0"
        assert trace_dict["confidence_score"] == 0.95
        assert trace_dict["decision_action"] == "AUTO"
    
    def test_to_json_conversion(self, sample_trace):
        """Test conversion to JSON string"""
        json_str = sample_trace.to_json()
        
        assert isinstance(json_str, str)
        
        # Parse back to verify valid JSON
        parsed = json.loads(json_str)
        assert parsed["uc_type"] == "UC-01"
        assert parsed["confidence_score"] == 0.95
    
    def test_timestamp_serialization(self, sample_trace):
        """Test timestamp is serialized to ISO format"""
        trace_dict = sample_trace.to_dict()
        
        timestamp_str = trace_dict["timestamp"]
        assert isinstance(timestamp_str, str)
        # Should be ISO format
        assert "T" in timestamp_str or "-" in timestamp_str


# ============================================================================
# TEST DECISION TRACE - INTEGRITY
# ============================================================================

class TestDecisionTraceIntegrity:
    """Test trace integrity verification with hash"""
    
    def test_compute_hash(self, sample_trace):
        """Test hash computation"""
        hash1 = sample_trace.compute_hash()
        
        assert isinstance(hash1, str)
        assert len(hash1) == 64  # SHA-256 hex digest length
    
    def test_hash_is_deterministic(self, sample_trace):
        """Test same trace produces same hash"""
        hash1 = sample_trace.compute_hash()
        hash2 = sample_trace.compute_hash()
        
        assert hash1 == hash2
    
    def test_different_traces_have_different_hashes(self):
        """Test different traces produce different hashes"""
        trace1 = DecisionTrace.create(
            uc_type="UC-01",
            rule_version="2.0.0",
            confidence_score=0.95,
            confidence_band="HIGH",
            decision_action="AUTO",
            detected_fields={},
            reasons=["test1"],
        )
        
        trace2 = DecisionTrace.create(
            uc_type="UC-02",  # Different UC
            rule_version="2.0.0",
            confidence_score=0.95,
            confidence_band="HIGH",
            decision_action="AUTO",
            detected_fields={},
            reasons=["test2"],
        )
        
        assert trace1.compute_hash() != trace2.compute_hash()


# ============================================================================
# TEST AUDIT LOGGER - APPEND-ONLY BEHAVIOR
# ============================================================================

class TestAuditLoggerAppendOnly:
    """Test AuditLogger append-only behavior"""
    
    def test_logger_initialization(self, temp_log_dir):
        """Test logger creates log directory"""
        logger = AuditLogger(log_dir=temp_log_dir)
        
        assert Path(temp_log_dir).exists()
        assert Path(temp_log_dir).is_dir()
    
    def test_log_decision_creates_file(self, audit_logger, sample_trace):
        """Test logging creates daily log file"""
        success = audit_logger.log_decision(sample_trace)
        
        assert success is True
        
        # Check file was created
        log_file = audit_logger._get_log_file_path(sample_trace.timestamp)
        assert log_file.exists()
    
    def test_log_decision_appends_to_file(self, audit_logger):
        """Test multiple logs append to same file"""
        trace1 = DecisionTrace.create(
            uc_type="UC-01",
            rule_version="2.0.0",
            confidence_score=0.95,
            confidence_band="HIGH",
            decision_action="AUTO",
            detected_fields={},
            reasons=["test1"],
        )
        
        trace2 = DecisionTrace.create(
            uc_type="UC-02",
            rule_version="2.0.0",
            confidence_score=0.90,
            confidence_band="HIGH",
            decision_action="AUTO",
            detected_fields={},
            reasons=["test2"],
        )
        
        audit_logger.log_decision(trace1)
        audit_logger.log_decision(trace2)
        
        # Read file and verify both traces
        log_file = audit_logger._get_log_file_path(trace1.timestamp)
        with open(log_file, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        assert len(lines) == 2
        
        # Verify both traces are in file
        trace1_found = any(trace1.trace_id in line for line in lines)
        trace2_found = any(trace2.trace_id in line for line in lines)
        assert trace1_found and trace2_found
    
    def test_log_includes_hash(self, audit_logger, sample_trace):
        """Test logged entry includes tamper-detection hash"""
        audit_logger.log_decision(sample_trace)
        
        # Read log file
        log_file = audit_logger._get_log_file_path(sample_trace.timestamp)
        with open(log_file, "r", encoding="utf-8") as f:
            line = f.readline()
        
        log_entry = json.loads(line)
        assert "hash" in log_entry
        assert len(log_entry["hash"]) == 64  # SHA-256


# ============================================================================
# TEST AUDIT LOGGER - RETRIEVAL
# ============================================================================

class TestAuditLoggerRetrieval:
    """Test trace retrieval from audit logs"""
    
    def test_get_traces_by_date(self, audit_logger, sample_trace):
        """Test retrieving traces for specific date"""
        audit_logger.log_decision(sample_trace)
        
        traces = audit_logger.get_traces_by_date(sample_trace.timestamp)
        
        assert len(traces) == 1
        assert traces[0]["trace_id"] == sample_trace.trace_id
        assert traces[0]["uc_type"] == "UC-01"
    
    def test_get_traces_empty_date(self, audit_logger):
        """Test retrieving traces for date with no logs"""
        past_date = datetime.now(timezone.utc) - timedelta(days=30)
        traces = audit_logger.get_traces_by_date(past_date)
        
        assert traces == []
    
    def test_get_trace_by_id(self, audit_logger, sample_trace):
        """Test finding trace by trace_id"""
        audit_logger.log_decision(sample_trace)
        
        found_trace = audit_logger.get_trace_by_id(sample_trace.trace_id, search_days=1)
        
        assert found_trace is not None
        assert found_trace["trace_id"] == sample_trace.trace_id
        assert found_trace["uc_type"] == "UC-01"
    
    def test_get_trace_by_id_not_found(self, audit_logger):
        """Test searching for non-existent trace_id"""
        found_trace = audit_logger.get_trace_by_id("non-existent-id", search_days=1)
        
        assert found_trace is None


# ============================================================================
# TEST AUDIT LOGGER - INTEGRITY VERIFICATION
# ============================================================================

class TestAuditLoggerIntegrityVerification:
    """Test trace integrity verification"""
    
    def test_verify_valid_trace(self, audit_logger, sample_trace):
        """Test verification of untampered trace"""
        audit_logger.log_decision(sample_trace)
        
        traces = audit_logger.get_traces_by_date(sample_trace.timestamp)
        assert len(traces) == 1
        
        is_valid = audit_logger.verify_trace_integrity(traces[0])
        assert is_valid is True
    
    def test_verify_tampered_trace(self, audit_logger, sample_trace):
        """Test detection of tampered trace"""
        audit_logger.log_decision(sample_trace)
        
        traces = audit_logger.get_traces_by_date(sample_trace.timestamp)
        trace = traces[0].copy()
        
        # Tamper with trace (change UC type)
        trace["uc_type"] = "UC-99"
        
        is_valid = audit_logger.verify_trace_integrity(trace)
        assert is_valid is False
    
    def test_verify_trace_missing_hash(self, audit_logger):
        """Test verification of trace without hash field"""
        trace_dict = {
            "trace_id": "test-id",
            "uc_type": "UC-01",
            # Missing "hash" field
        }
        
        is_valid = audit_logger.verify_trace_integrity(trace_dict)
        assert is_valid is False


# ============================================================================
# TEST GLOBAL AUDIT LOGGER SINGLETON
# ============================================================================

class TestGlobalAuditLogger:
    """Test global audit logger singleton"""
    
    def test_get_audit_logger_singleton(self, temp_log_dir):
        """Test get_audit_logger returns singleton"""
        reset_audit_logger()
        
        logger1 = get_audit_logger(log_dir=temp_log_dir)
        logger2 = get_audit_logger(log_dir=temp_log_dir)
        
        assert logger1 is logger2  # Same instance
    
    def test_reset_audit_logger(self, temp_log_dir):
        """Test reset_audit_logger clears singleton"""
        reset_audit_logger()
        
        logger1 = get_audit_logger(log_dir=temp_log_dir)
        reset_audit_logger()
        logger2 = get_audit_logger(log_dir=temp_log_dir)
        
        assert logger1 is not logger2  # Different instances after reset


# ============================================================================
# TEST INTEGRATION WITH FLOW ROUTER
# ============================================================================

class TestAuditTraceIntegration:
    """Test integration of audit trace with FlowRouter"""
    
    def test_decision_trace_captures_all_fields(self):
        """Test DecisionTrace captures complete decision context"""
        trace = DecisionTrace.create(
            uc_type="UC-01",
            rule_version="2.0.0",
            confidence_score=0.95,
            confidence_band="HIGH",
            decision_action="AUTO",
            detected_fields={
                "registration_id": "missing",
                "name": "Test Company",
            },
            reasons=[
                "registration_id is absent → New business registration",
                "company_name provided"
            ],
            user_override=False,
            override_reason=None,
            request_metadata={
                "has_registration_id": False,
                "request_keys": ["name", "address", "phone"]
            }
        )
        
        # Verify all fields captured
        assert trace.uc_type == "UC-01"
        assert trace.rule_version == "2.0.0"
        assert trace.confidence_score == 0.95
        assert trace.confidence_band == "HIGH"
        assert trace.decision_action == "AUTO"
        assert "registration_id" in trace.detected_fields
        assert len(trace.reasons) == 2
        assert trace.user_override is False
        assert "request_keys" in trace.request_metadata
    
    def test_decision_trace_with_user_override(self):
        """Test DecisionTrace captures user override information"""
        trace = DecisionTrace.create(
            uc_type="UC-02",
            rule_version="2.0.0",
            confidence_score=0.65,
            confidence_band="MEDIUM",
            decision_action="WARN",
            detected_fields={},
            reasons=["User override applied"],
            user_override=True,
            override_reason="User rule 'force-amendment' applied",
            request_metadata={}
        )
        
        assert trace.user_override is True
        assert trace.override_reason == "User rule 'force-amendment' applied"
        assert trace.confidence_band == "MEDIUM"
        assert trace.decision_action == "WARN"
    
    def test_decision_trace_serializable_to_json(self):
        """Test DecisionTrace can be fully serialized to JSON"""
        trace = DecisionTrace.create(
            uc_type="UC-03",
            rule_version="2.0.0",
            confidence_score=0.88,
            confidence_band="HIGH",
            decision_action="WARN",
            detected_fields={"termination_reason": "VOLUNTARY_DISSOLUTION"},
            reasons=["termination_reason present: VOLUNTARY_DISSOLUTION"],
            user_override=False,
            request_metadata={"has_registration_id": True}
        )
        
        json_str = trace.to_json()
        
        # Should be valid JSON
        parsed = json.loads(json_str)
        assert parsed["uc_type"] == "UC-03"
        assert parsed["confidence_score"] == 0.88
        assert parsed["detected_fields"]["termination_reason"] == "VOLUNTARY_DISSOLUTION"


# ============================================================================
# TEST EDGE CASES
# ============================================================================

class TestAuditTraceEdgeCases:
    """Test edge cases and error handling"""
    
    def test_trace_with_empty_metadata(self):
        """Test trace creation with minimal metadata"""
        trace = DecisionTrace.create(
            uc_type="UC-01",
            rule_version="2.0.0",
            confidence_score=0.95,
            confidence_band="HIGH",
            decision_action="AUTO",
            detected_fields={},
            reasons=[],
        )
        
        assert trace.trace_id is not None
        assert trace.timestamp is not None
        assert trace.detected_fields == {}
        assert trace.reasons == []
        assert trace.request_metadata == {}
    
    def test_trace_with_complex_detected_fields(self):
        """Test trace with complex nested detected fields"""
        trace = DecisionTrace.create(
            uc_type="UC-02",
            rule_version="2.0.0",
            confidence_score=0.92,
            confidence_band="HIGH",
            decision_action="AUTO",
            detected_fields={
                "registration_id": "REG-12345",
                "amendment_fields": [
                    "charter_capital_change",
                    "headquarters_change"
                ],
                "changes": {
                    "old_capital": 1000000,
                    "new_capital": 2000000
                }
            },
            reasons=["Multiple amendment fields detected"],
        )
        
        assert "amendment_fields" in trace.detected_fields
        assert isinstance(trace.detected_fields["amendment_fields"], list)
        assert isinstance(trace.detected_fields["changes"], dict)
    
    def test_log_decision_handles_io_error(self, audit_logger, sample_trace):
        """Test logger handles IO errors gracefully"""
        # Make log directory read-only to force error
        import os
        log_dir = Path(audit_logger.log_dir)
        
        # First successful log
        success1 = audit_logger.log_decision(sample_trace)
        assert success1 is True
        
        # Make directory read-only (platform-specific)
        try:
            os.chmod(log_dir, 0o444)
            
            # Second log should fail but return False (not raise exception)
            trace2 = DecisionTrace.create(
                uc_type="UC-02",
                rule_version="2.0.0",
                confidence_score=0.90,
                confidence_band="HIGH",
                decision_action="AUTO",
                detected_fields={},
                reasons=["test"],
            )
            
            success2 = audit_logger.log_decision(trace2)
            # May succeed or fail depending on permissions, but shouldn't crash
            assert isinstance(success2, bool)
            
        finally:
            # Restore permissions
            os.chmod(log_dir, 0o755)
