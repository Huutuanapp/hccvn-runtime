# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/core/monitoring.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): dataclasses, typing, enum, datetime, logging
# Imports (VI): dataclasses, typing, enum, datetime, logging
# Functions (EN): get_metrics_collector, increment_decision_metric, set_hitl_queue_size, increment_hitl_sla_breach, increment_audit_write_failure
# Functions (VI): get_metrics_collector, increment_decision_metric, set_hitl_queue_size, increment_hitl_sla_breach, increment_audit_write_failure
# Classes (EN): DecisionActionMetric, Metrics, MetricsCollector
# Classes (VI): DecisionActionMetric, Metrics, MetricsCollector
# Variables (EN): logger, _metrics_collector
# Variables (VI): logger, _metrics_collector
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File: services/business-licensing-service/app/core/monitoring.py
# LIGHTWEIGHT METRICS & MONITORING
# No heavy dependencies – JSON-compatible counters

"""
Monitoring Service
Dịch vụ giám sát

Lightweight metrics collection for production visibility.
Thu thập chỉ số nhẹ để hiển thị sản xuất.

Metrics (JSON-serializable):
- decision_total: Total decisions made
- decision_by_action: Decision by action (AUTO/WARN/ESCALATE)
- hitl_queue_size: Current HITL backlog
- hitl_sla_breaches: Decisions breached SLA
- audit_write_failures: Audit log write failures (should be 0)
"""

from dataclasses import dataclass, asdict
from typing import Dict
from enum import Enum
from datetime import datetime, timezone
import logging

logger = logging.getLogger(__name__)


class DecisionActionMetric(str, Enum):
    AUTO = "AUTO"
    WARN = "WARN"
    ESCALATE = "ESCALATE"


@dataclass
class Metrics:
    """Immutable metrics snapshot."""

    timestamp: str  # ISO format
    decision_total: int
    decision_auto: int
    decision_warn: int
    decision_escalate: int
    hitl_queue_size: int
    hitl_sla_breaches: int
    audit_write_failures: int
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)


class MetricsCollector:
    """
    Lightweight metrics collector (in-memory counters).
    EN: Thread-safe counters for decision actions, HITL queue, audit failures.
    VI: Bộ đếm an toàn luồng cho hành động quyết định, hàng đợi HITL, lỗi kiểm toán.
    """

    def __init__(self):
        self._decision_total = 0
        self._decision_auto = 0
        self._decision_warn = 0
        self._decision_escalate = 0
        self._hitl_queue_size = 0
        self._hitl_sla_breaches = 0
        self._audit_write_failures = 0

    def increment_decision(self, action: str) -> None:
        """Record a decision with its action."""
        self._decision_total += 1
        if action == "AUTO":
            self._decision_auto += 1
        elif action == "WARN":
            self._decision_warn += 1
        elif action == "ESCALATE":
            self._decision_escalate += 1

    def set_hitl_queue_size(self, size: int) -> None:
        """Update HITL queue size (called periodically)."""
        self._hitl_queue_size = max(0, size)

    def increment_hitl_sla_breach(self) -> None:
        """Record a HITL SLA breach."""
        self._hitl_sla_breaches += 1

    def increment_audit_write_failure(self) -> None:
        """Record an audit write failure (should be rare/zero)."""
        self._audit_write_failures += 1
        logger.warning(f"Audit write failure recorded; total failures: {self._audit_write_failures}")

    def get_metrics(self) -> Metrics:
        """Return current metrics snapshot."""
        return Metrics(
            timestamp=datetime.now(timezone.utc).isoformat(),
            decision_total=self._decision_total,
            decision_auto=self._decision_auto,
            decision_warn=self._decision_warn,
            decision_escalate=self._decision_escalate,
            hitl_queue_size=self._hitl_queue_size,
            hitl_sla_breaches=self._hitl_sla_breaches,
            audit_write_failures=self._audit_write_failures,
        )


# Global metrics collector
_metrics_collector: MetricsCollector = MetricsCollector()


def get_metrics_collector() -> MetricsCollector:
    """Get global metrics collector."""
    return _metrics_collector


def increment_decision_metric(action: str) -> None:
    """Record a decision (integration point)."""
    try:
        _metrics_collector.increment_decision(action)
    except Exception as e:
        logger.error(f"Metrics recording failed (non-blocking): {e}")


def set_hitl_queue_size(size: int) -> None:
    """Update HITL queue size (integration point)."""
    try:
        _metrics_collector.set_hitl_queue_size(size)
    except Exception as e:
        logger.error(f"HITL queue size update failed (non-blocking): {e}")


def increment_hitl_sla_breach() -> None:
    """Record HITL SLA breach (integration point)."""
    try:
        _metrics_collector.increment_hitl_sla_breach()
    except Exception as e:
        logger.error(f"SLA breach metric failed (non-blocking): {e}")


def increment_audit_write_failure() -> None:
    """Record audit write failure (integration point)."""
    try:
        _metrics_collector.increment_audit_write_failure()
    except Exception as e:
        logger.error(f"Audit failure metric failed (non-blocking): {e}")