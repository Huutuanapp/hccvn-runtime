# ============================================
# File: hccvn-runtime/services/business-licensing-service/verify_audit.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): logging, app.services.ai.flow_router, app.services.ai.audit_trace, datetime, os
# Imports (VI): logging, app.services.ai.flow_router, app.services.ai.audit_trace, datetime, os
# Functions (EN): none
# Functions (VI): none
# Classes (EN): none
# Classes (VI): none
# Variables (EN): logger, router, decision, log_dir
# Variables (VI): logger, router, decision, log_dir
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""Quick verification of audit logging"""
import logging
from app.services.ai.flow_router import FlowRouter
from app.services.ai.audit_trace import get_audit_logger
from datetime import datetime, timezone
import os

logger = logging.getLogger(__name__)

# Create router and make a decision
router = FlowRouter()
decision = router.detect_uc({"name": "Test Company"})

logger.info("=" * 60)
logger.info("AUDIT LOGGING VERIFICATION")
logger.info("=" * 60)
logger.info(f"Decision: {decision.selected_uc.value}")
logger.info(f"Action: {decision.action.value}")
logger.info(f"Confidence: {decision.confidence_score}")

# Check if audit log was created
log_dir = "logs/audit"
if os.path.exists(log_dir):
    log_files = os.listdir(log_dir)
    logger.info(f"✅ Audit logs created: {len(log_files)} file(s)")
    for log_file in log_files:
        file_path = os.path.join(log_dir, log_file)
        file_size = os.path.getsize(file_path)
        logger.info(f"   - {log_file} ({file_size} bytes)")
    
    # Show last trace
    audit_logger = get_audit_logger()
    traces = audit_logger.get_traces_by_date(datetime.now(timezone.utc))
    logger.info(f"✅ Traces logged today: {len(traces)}")
    if traces:
        last_trace = traces[-1]
        logger.info(f"   Last trace ID: {last_trace['trace_id']}")
        logger.info(f"   UC Type: {last_trace['uc_type']}")
        logger.info(f"   Action: {last_trace['decision_action']}")
        logger.info(f"   Rule Version: {last_trace['rule_version']}")
else:
    logger.error(f"❌ Audit log directory not found: {log_dir}")

logger.info("=" * 60)
