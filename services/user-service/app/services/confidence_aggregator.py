# ============================================
# File: hccvn-runtime/services/user-service/app/services/confidence_aggregator.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): datetime, enum, typing, logging
# Imports (VI): datetime, enum, typing, logging
# Functions (EN): none
# Functions (VI): none
# Classes (EN): ConfidenceLevel, ConfidenceAgent
# Classes (VI): ConfidenceLevel, ConfidenceAgent
# Variables (EN): logger
# Variables (VI): logger
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# =========================================================
# File Path: services/user-service/app/services/confidence_aggregator.py
# =========================================================
"""
Confidence Agent (C4-3 FINAL)

EN:
- Deterministic Confidence AI Agent (rules-first).
- Produces confidence decision + explanation.
- No ML inference.
- No DB, no JWT, no router.
- Callable by AI pipeline, policy engine, or governance layer.

VI:
- AI Agent tính độ tin cậy theo quy tắc xác định.
- Xuất quyết định + giải thích.
- Không suy luận ML.
- Không truy cập DB, không biết JWT.
- Dùng cho AI Agent / AGI của HCCVN-AI.
"""

from datetime import datetime
from enum import Enum
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


# =========================================================
# ENUMS
# =========================================================

class ConfidenceLevel(str, Enum):
    """EN/VI: Confidence level classification"""
    VERY_LOW = "very_low"      # < 0.2
    LOW = "low"                # 0.2 – 0.4
    MEDIUM = "medium"          # 0.4 – 0.6
    HIGH = "high"              # 0.6 – 0.8
    VERY_HIGH = "very_high"    # ≥ 0.8


# =========================================================
# AI CONFIDENCE AGENT
# =========================================================

class ConfidenceAgent:
    """
    EN:
    Deterministic AI Agent that evaluates confidence
    using explicit rules and human feedback signals.

    VI:
    AI Agent xác định độ tin cậy dựa trên quy tắc rõ ràng
    và tín hiệu phản hồi con người.
    """

    AGENT_NAME = "confidence_agent"
    RULES_VERSION = "1.0"

    WEIGHTS = {
        "completeness": 0.25,
        "quality": 0.25,
        "feedback": 0.25,
        "rules": 0.25,
    }

    # =====================================================
    # PUBLIC ENTRYPOINT (AGENT CALL)
    # =====================================================

    def evaluate(
        self,
        *,
        data_completeness: float,
        data_quality: float,
        feedback_coverage: float,
        rule_match_score: float,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        EN:
        Evaluate confidence and return AI agent decision.

        VI:
        Đánh giá độ tin cậy và trả về quyết định AI Agent.

        INPUT (normalized, validated by caller):
        - data_completeness: 0.0–1.0
        - data_quality: 0.0–1.0
        - feedback_coverage: 0.0–1.0
        - rule_match_score: 0.0–1.0

        OUTPUT:
        - confidence_score
        - confidence_level
        - explanation (human-readable)
        """

        self._validate_inputs(
            data_completeness,
            data_quality,
            feedback_coverage,
            rule_match_score,
        )

        score = (
            data_completeness * self.WEIGHTS["completeness"]
            + data_quality * self.WEIGHTS["quality"]
            + feedback_coverage * self.WEIGHTS["feedback"]
            + rule_match_score * self.WEIGHTS["rules"]
        )

        level = self._map_level(score)

        decision = {
            "agent": self.AGENT_NAME,
            "rules_version": self.RULES_VERSION,
            "confidence_score": round(score, 4),
            "confidence_level": level,
            "explanation": self._explain(
                score=score,
                completeness=data_completeness,
                quality=data_quality,
                feedback=feedback_coverage,
                rules=rule_match_score,
                context=context or {},
            ),
            "evaluated_at": datetime.utcnow().isoformat(),
        }

        logger.info(
            "ConfidenceAgent decision: score=%.2f level=%s",
            score,
            level,
        )

        return decision

    # =====================================================
    # INTERNAL LOGIC
    # =====================================================

    @staticmethod
    def _validate_inputs(*scores: float) -> None:
        for s in scores:
            if not 0.0 <= s <= 1.0:
                raise ValueError("All confidence inputs must be between 0.0 and 1.0")

    @staticmethod
    def _map_level(score: float) -> str:
        if score < 0.2:
            return ConfidenceLevel.VERY_LOW.value
        if score < 0.4:
            return ConfidenceLevel.LOW.value
        if score < 0.6:
            return ConfidenceLevel.MEDIUM.value
        if score < 0.8:
            return ConfidenceLevel.HIGH.value
        return ConfidenceLevel.VERY_HIGH.value

    def _explain(
        self,
        *,
        score: float,
        completeness: float,
        quality: float,
        feedback: float,
        rules: float,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        EN:
        Human-readable explanation for governance & audit.

        VI:
        Giải thích rõ ràng cho kiểm toán & human-in-the-loop.
        """

        return {
            "summary": f"Total confidence score = {round(score, 2)}",
            "components": {
                "data_completeness": self._component_block(
                    completeness, "Completeness of required fields"
                ),
                "data_quality": self._component_block(
                    quality, "Data format & consistency"
                ),
                "feedback_coverage": self._component_block(
                    feedback, "Human feedback availability"
                ),
                "rule_matching": self._component_block(
                    rules, "Business rule alignment"
                ),
            },
            "context": context,
        }

    @staticmethod
    def _component_block(score: float, description: str) -> Dict[str, Any]:
        return {
            "score": round(score, 4),
            "description": description,
        }