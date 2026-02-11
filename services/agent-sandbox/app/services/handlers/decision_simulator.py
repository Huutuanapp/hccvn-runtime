# ============================================
# File: hccvn-runtime/services/agent-sandbox/app/services/handlers/decision_simulator.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, dataclasses, datetime, core.logging
# Imports (VI): typing, dataclasses, datetime, core.logging
# Functions (EN): none
# Functions (VI): none
# Classes (EN): SimulatedDecision, DecisionSimulator
# Classes (VI): SimulatedDecision, DecisionSimulator
# Variables (EN): logger
# Variables (VI): logger
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/agent-sandbox/app/services/handlers/decision_simulator.py

Purpose (EN):
Decision simulator for agent sandbox
Simulates agent decisions WITHOUT affecting actual system state
- No database writes
- No request blocking
- Pure simulation mode

Purpose (VI):
Bộ mô phỏng quyết định cho sandbox agent
Mô phỏng quyết định agent KHÔNG ảnh hưởng đến trạng thái hệ thống thực tế
- Không ghi vào cơ sở dữ liệu
- Không chặn yêu cầu
- Chế độ mô phỏng thuần túy
"""

from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from datetime import datetime
from app.core.logging import get_logger

logger = get_logger("decision-simulator")
logger.service = "decision-simulator"


@dataclass
class SimulatedDecision:
    """EN: A simulated decision result (no effect on real system)"""

    action: str
    reasoning: str
    confidence: float
    affected_entities: List[str]
    simulation_mode: bool = True
    timestamp: str = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.utcnow().isoformat() + "Z"


class DecisionSimulator:
    """
    EN: Simulate agent decisions without affecting the system
    VI: Mô phỏng quyết định agent mà không ảnh hưởng đến hệ thống
    """

    def __init__(self):
        """Initialize decision simulator"""
        self.decisions_log: List[SimulatedDecision] = []

    async def simulate_approval_decision(
        self,
        entity_type: str,
        entity_id: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> SimulatedDecision:
        """
        EN: Simulate an approval decision (e.g., for a procedure)
        VI: Mô phỏng quyết định phê duyệt (ví dụ: cho một quy trình)

        IMPORTANT: This is SIMULATION ONLY
        - No actual approval is recorded
        - No state is changed
        - Result is for testing/analysis only

        Args:
            entity_type: Type of entity (e.g., "procedure", "case")
            entity_id: Entity identifier
            context: Additional decision context

        Returns:
            SimulatedDecision object
        """
        logger.info(
            f"Simulating approval for {entity_type}:{entity_id} (NO EFFECT)"
        )

        # EN: Simulate decision based on simple heuristics
        # VI: Mô phỏng quyết định dựa trên heuristics đơn giản
        confidence = 0.85  # EN: Base confidence score / VI: Điểm tin tưởng cơ sở

        # EN: Adjust confidence based on context
        # VI: Điều chỉnh tin tưởng dựa trên bối cảnh
        if context:
            if context.get("is_high_risk"):
                confidence -= 0.2
            if context.get("is_verified"):
                confidence += 0.1

        decision = SimulatedDecision(
            action="APPROVE",
            reasoning=f"Simulated approval for {entity_type} based on standard criteria",
            confidence=min(1.0, max(0.0, confidence)),
            affected_entities=[f"{entity_type}:{entity_id}"],
        )

        self.decisions_log.append(decision)
        logger.info(f"Simulated decision logged: {decision.action}")
        return decision

    async def simulate_rejection_decision(
        self,
        entity_type: str,
        entity_id: str,
        reason: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> SimulatedDecision:
        """
        EN: Simulate a rejection decision
        VI: Mô phỏng quyết định từ chối

        IMPORTANT: This is SIMULATION ONLY
        - No actual rejection is recorded
        - No state is changed
        - Result is for testing/analysis only

        Args:
            entity_type: Type of entity
            entity_id: Entity identifier
            reason: Rejection reason
            context: Additional decision context

        Returns:
            SimulatedDecision object
        """
        logger.info(
            f"Simulating rejection for {entity_type}:{entity_id} (NO EFFECT)"
        )

        decision = SimulatedDecision(
            action="REJECT",
            reasoning=reason or f"Simulated rejection for {entity_type}",
            confidence=0.72,
            affected_entities=[f"{entity_type}:{entity_id}"],
        )

        self.decisions_log.append(decision)
        return decision

    async def simulate_route_decision(
        self,
        entity_type: str,
        entity_id: str,
        available_routes: List[str],
        context: Optional[Dict[str, Any]] = None,
    ) -> SimulatedDecision:
        """
        EN: Simulate a routing decision (e.g., to which department)
        VI: Mô phỏng quyết định định tuyến (ví dụ: tới phòng ban nào)

        IMPORTANT: This is SIMULATION ONLY
        - No actual routing is applied
        - No state is changed

        Args:
            entity_type: Type of entity
            entity_id: Entity identifier
            available_routes: List of possible destinations
            context: Additional decision context

        Returns:
            SimulatedDecision object
        """
        logger.info(
            f"Simulating route decision for {entity_type}:{entity_id} (NO EFFECT)"
        )

        # EN: Simulate simple routing to first available route
        # VI: Mô phỏng định tuyến đơn giản đến tuyến đầu tiên có sẵn
        selected_route = available_routes[0] if available_routes else "default"

        decision = SimulatedDecision(
            action="ROUTE",
            reasoning=f"Routed {entity_type} to {selected_route} (simulated)",
            confidence=0.88,
            affected_entities=[f"{entity_type}:{entity_id}", selected_route],
        )

        self.decisions_log.append(decision)
        return decision

    def get_decision_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """
        EN: Get history of simulated decisions
        VI: Lấy lịch sử quyết định được mô phỏng

        Args:
            limit: Maximum number of decisions to return

        Returns:
            List of simulated decisions
        """
        return [
            {
                "action": d.action,
                "reasoning": d.reasoning,
                "confidence": d.confidence,
                "affected_entities": d.affected_entities,
                "timestamp": d.timestamp,
            }
            for d in self.decisions_log[-limit:]
        ]

    def clear_history(self) -> None:
        """
        EN: Clear decision history
        VI: Xóa lịch sử quyết định
        """
        self.decisions_log.clear()
        logger.info("Simulated decision history cleared")