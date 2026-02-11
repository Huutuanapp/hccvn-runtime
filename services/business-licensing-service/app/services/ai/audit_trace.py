# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/ai/audit_trace.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, dataclasses, datetime, enum, json, logging, uuid, hashlib, pathlib
# Imports (VI): typing, dataclasses, datetime, enum, json, logging, uuid, hashlib, pathlib
# Functions (EN): get_audit_logger, reset_audit_logger
# Functions (VI): get_audit_logger, reset_audit_logger
# Classes (EN): DecisionTrace, AuditLogger
# Classes (VI): DecisionTrace, AuditLogger
# Variables (EN): logger, _global_audit_logger
# Variables (VI): logger, _global_audit_logger
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/services/ai/audit_trace.py
Purpose: Immutable Decision Trace & Append-Only Audit Logger
EN: Tamper-resistant audit trail for AI decision-making
VI: Nhật ký kiểm toán chống giả mạo cho quyết định AI

PHASE 5.3 - DECISION TRACE & LEGAL AUDIT LOG:
- Immutable DecisionTrace model
- Append-only audit logging
- Legal compliance & traceability
- Tamper-resistant by design
"""

from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from enum import Enum
import json
import logging
import uuid
import hashlib
from pathlib import Path

logger = logging.getLogger(__name__)


# ============================================================================
# DECISION TRACE MODEL (IMMUTABLE)
# ============================================================================

@dataclass(frozen=True)
class DecisionTrace:
    """
    Immutable audit trace for AI flow routing decisions.
    
    EN: Captures complete decision context for legal compliance and audit.
    VI: Ghi lại toàn bộ ngữ cảnh quyết định cho tuân thủ pháp lý và kiểm toán.
    
    Immutability:
    -------------
    This dataclass is frozen (immutable after creation) to ensure:
    - No accidental modification after logging
    - Tamper-resistant audit trail
    - Legal compliance for decision traceability
    
    Fields:
    -------
    trace_id: Unique identifier for this decision (UUID)
    timestamp: When decision was made (UTC)
    uc_type: Selected Use Case (UC-01, UC-02, etc.)
    rule_version: Rule version used for detection
    confidence_score: Confidence level (0.0-1.0)
    confidence_band: HIGH/MEDIUM/LOW confidence band
    decision_action: AUTO/WARN/ESCALATE action
    detected_fields: Fields that influenced decision
    reasons: List of decision factors
    user_override: Whether user override was applied
    request_metadata: Additional request context
    """
    
    # Core identification
    trace_id: str
    timestamp: datetime
    
    # Decision details
    uc_type: str
    rule_version: str
    confidence_score: float
    confidence_band: str
    decision_action: str
    
    # Decision context
    detected_fields: Dict[str, Any]
    reasons: List[str]
    user_override: bool
    override_reason: Optional[str] = None
    
    # Request context
    request_metadata: Dict[str, Any] = field(default_factory=dict)
    
    # Audit metadata
    service_name: str = "business-licensing-service"
    component: str = "ai-flow-router"
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert to dictionary for serialization.
        
        EN: Converts frozen dataclass to dict for JSON serialization.
        VI: Chuyển đổi dataclass bất biến sang dict để tuần tự hóa JSON.
        """
        data = asdict(self)
        # Convert datetime to ISO format string
        if isinstance(data.get("timestamp"), datetime):
            data["timestamp"] = data["timestamp"].isoformat()
        return data
    
    def to_json(self) -> str:
        """
        Convert to JSON string.
        
        EN: Serializes trace to compact JSON string.
        VI: Tuần tự hóa trace sang chuỗi JSON gọn.
        """
        return json.dumps(self.to_dict(), ensure_ascii=False, separators=(',', ':'))
    
    def compute_hash(self) -> str:
        """
        Compute SHA-256 hash of trace content.
        
        EN: Creates tamper-detection hash of decision trace.
        VI: Tạo hash SHA-256 để phát hiện giả mạo.
        
        Returns:
        --------
        str: Hexadecimal SHA-256 hash
        """
        content = self.to_json()
        return hashlib.sha256(content.encode('utf-8')).hexdigest()
    
    @staticmethod
    def create(
        uc_type: str,
        rule_version: str,
        confidence_score: float,
        confidence_band: str,
        decision_action: str,
        detected_fields: Dict[str, Any],
        reasons: List[str],
        user_override: bool = False,
        override_reason: Optional[str] = None,
        request_metadata: Optional[Dict[str, Any]] = None
    ) -> "DecisionTrace":
        """
        Factory method to create immutable DecisionTrace.
        
        EN: Creates new trace with auto-generated trace_id and timestamp.
        VI: Tạo trace mới với trace_id và timestamp tự động.
        
        Parameters:
        -----------
        uc_type: Selected Use Case (UC-01, UC-02, etc.)
        rule_version: Rule version used (e.g., "2.0.0")
        confidence_score: Confidence level (0.0-1.0)
        confidence_band: HIGH/MEDIUM/LOW
        decision_action: AUTO/WARN/ESCALATE
        detected_fields: Fields that influenced decision
        reasons: List of decision factors
        user_override: Whether user override was applied
        override_reason: Reason for override (if applicable)
        request_metadata: Additional request context
        
        Returns:
        --------
        DecisionTrace: Immutable trace object
        """
        return DecisionTrace(
            trace_id=str(uuid.uuid4()),
            timestamp=datetime.now(timezone.utc),
            uc_type=uc_type,
            rule_version=rule_version,
            confidence_score=confidence_score,
            confidence_band=confidence_band,
            decision_action=decision_action,
            detected_fields=detected_fields,
            reasons=reasons,
            user_override=user_override,
            override_reason=override_reason,
            request_metadata=request_metadata or {}
        )


# ============================================================================
# AUDIT LOGGER (APPEND-ONLY)
# ============================================================================

class AuditLogger:
    """
    Append-only audit logger for decision traces.
    
    EN: Writes decision traces to append-only log files for legal compliance.
    VI: Ghi trace quyết định vào file log chỉ-thêm cho tuân thủ pháp lý.
    
    Design:
    -------
    - Append-only: No modification or deletion of logs
    - Daily rotation: One log file per day
    - JSON Lines format: One trace per line for easy parsing
    - Tamper detection: Each trace includes content hash
    
    Storage Structure:
    ------------------
    logs/audit/
        decision_trace_2025-01-01.jsonl
        decision_trace_2025-01-02.jsonl
        ...
    """
    
    def __init__(self, log_dir: str = "logs/audit"):
        """
        Initialize audit logger.
        
        EN: Sets up log directory for append-only audit files.
        VI: Thiết lập thư mục log cho các file kiểm toán chỉ-thêm.
        
        Parameters:
        -----------
        log_dir: Directory path for audit logs (default: logs/audit)
        """
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"AuditLogger initialized: log_dir={self.log_dir}")
    
    def _get_log_file_path(self, date: datetime) -> Path:
        """
        Get log file path for specific date.
        
        EN: Returns path to daily log file (creates if not exists).
        VI: Trả về đường dẫn file log hàng ngày (tạo nếu chưa tồn tại).
        
        Parameters:
        -----------
        date: Date for log file
        
        Returns:
        --------
        Path: Path to log file (e.g., logs/audit/decision_trace_2025-01-01.jsonl)
        """
        date_str = date.strftime("%Y-%m-%d")
        return self.log_dir / f"decision_trace_{date_str}.jsonl"
    
    def log_decision(self, trace: DecisionTrace) -> bool:
        """
        Log decision trace to append-only audit file.
        
        EN: Writes trace to daily log file in JSON Lines format.
        VI: Ghi trace vào file log hàng ngày theo định dạng JSON Lines.
        
        Parameters:
        -----------
        trace: Immutable DecisionTrace to log
        
        Returns:
        --------
        bool: True if logged successfully, False otherwise
        
        Format:
        -------
        Each line in log file:
        {"trace_id": "...", "timestamp": "...", ..., "hash": "..."}
        """
        try:
            log_file = self._get_log_file_path(trace.timestamp)
            
            # Prepare log entry with tamper-detection hash
            log_entry = trace.to_dict()
            log_entry["hash"] = trace.compute_hash()
            
            # Append to log file (JSON Lines format)
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")
            
            logger.info(
                f"Decision trace logged: trace_id={trace.trace_id}, "
                f"uc_type={trace.uc_type}, action={trace.decision_action}"
            )
            return True
            
        except Exception as e:
            logger.error(f"Failed to log decision trace: {e}", exc_info=True)
            return False
    
    def get_traces_by_date(self, date: datetime) -> List[Dict[str, Any]]:
        """
        Retrieve all traces for specific date.
        
        EN: Reads traces from daily log file.
        VI: Đọc các trace từ file log hàng ngày.
        
        Parameters:
        -----------
        date: Date to retrieve traces for
        
        Returns:
        --------
        List[Dict]: List of trace dictionaries (empty if file not found)
        """
        log_file = self._get_log_file_path(date)
        
        if not log_file.exists():
            return []
        
        traces = []
        try:
            with open(log_file, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        traces.append(json.loads(line))
            return traces
        except Exception as e:
            logger.error(f"Failed to read traces from {log_file}: {e}")
            return []
    
    def get_trace_by_id(self, trace_id: str, search_days: int = 7) -> Optional[Dict[str, Any]]:
        """
        Find trace by trace_id (searches recent days).
        
        EN: Searches for trace across recent log files.
        VI: Tìm kiếm trace qua các file log gần đây.
        
        Parameters:
        -----------
        trace_id: Trace ID to find
        search_days: Number of days to search backwards (default: 7)
        
        Returns:
        --------
        Optional[Dict]: Trace dictionary if found, None otherwise
        """
        from datetime import timedelta
        
        end_date = datetime.now(timezone.utc)
        for days_back in range(search_days):
            search_date = end_date - timedelta(days=days_back)
            traces = self.get_traces_by_date(search_date)
            
            for trace in traces:
                if trace.get("trace_id") == trace_id:
                    return trace
        
        return None
    
    def verify_trace_integrity(self, trace_dict: Dict[str, Any]) -> bool:
        """
        Verify trace has not been tampered with.
        
        EN: Checks if stored hash matches computed hash of trace content.
        VI: Kiểm tra hash đã lưu có khớp với hash tính toán từ nội dung trace.
        
        Parameters:
        -----------
        trace_dict: Trace dictionary from log file (includes "hash" field)
        
        Returns:
        --------
        bool: True if hash matches (not tampered), False otherwise
        """
        stored_hash = trace_dict.pop("hash", None)
        if not stored_hash:
            logger.warning("Trace missing hash field - cannot verify integrity")
            return False
        
        # Reconstruct trace content (without hash)
        content = json.dumps(trace_dict, ensure_ascii=False, separators=(',', ':'))
        computed_hash = hashlib.sha256(content.encode('utf-8')).hexdigest()
        
        is_valid = (stored_hash == computed_hash)
        if not is_valid:
            logger.error(
                f"INTEGRITY VIOLATION: Trace {trace_dict.get('trace_id')} "
                f"hash mismatch (expected: {stored_hash}, got: {computed_hash})"
            )
        
        return is_valid


# ============================================================================
# GLOBAL AUDIT LOGGER SINGLETON
# ============================================================================

_global_audit_logger: Optional[AuditLogger] = None


def get_audit_logger(log_dir: str = "logs/audit") -> AuditLogger:
    """
    Get global audit logger singleton.
    
    EN: Returns shared audit logger instance (creates if not exists).
    VI: Trả về instance logger kiểm toán dùng chung (tạo nếu chưa tồn tại).
    
    Parameters:
    -----------
    log_dir: Directory for audit logs (used only on first call)
    
    Returns:
    --------
    AuditLogger: Global singleton instance
    """
    global _global_audit_logger
    
    if _global_audit_logger is None:
        _global_audit_logger = AuditLogger(log_dir=log_dir)
        logger.info("Global audit logger created")
    
    return _global_audit_logger


def reset_audit_logger() -> None:
    """
    Reset global audit logger (for testing only).
    
    EN: Clears global logger singleton to allow reconfiguration.
    VI: Xóa logger singleton để cho phép cấu hình lại.
    
    WARNING: Only use in tests, never in production.
    """
    global _global_audit_logger
    _global_audit_logger = None
    logger.warning("Global audit logger reset (testing only)")
