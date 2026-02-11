# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/core/flow_router_integration.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, sqlalchemy.orm, logging, app.services.ai.flow_router, app.services.ai.user_rules, app.services.ai.explainability, app.core.db.database
# Imports (VI): typing, sqlalchemy.orm, logging, app.services.ai.flow_router, app.services.ai.user_rules, app.services.ai.explainability, app.core.db.database
# Functions (EN): get_flow_router, get_user_rules_service, get_explainability_service, detect_uc_from_request, attach_ai_decision_to_response
# Functions (VI): get_flow_router, get_user_rules_service, get_explainability_service, detect_uc_from_request, attach_ai_decision_to_response
# Classes (EN): none
# Classes (VI): none
# Variables (EN): logger, _flow_router_instance
# Variables (VI): logger, _flow_router_instance
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/core/flow_router_integration.py
Purpose: Dependency injection and middleware for AI Flow Router integration
EN: Provides FastAPI dependencies for flow router and explainability across all UC routers
VI: Cung cấp các phụ thuộc FastAPI cho flow router và tính giải thích trên tất cả UC router

PHASE 13 - INTEGRATION:
- Inject flow_router into all UC API routers
- Detect UC type from incoming request
- Attach explainability to all responses
- Ensure backward compatibility (optional, not breaking)
"""

from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
import logging

from app.services.ai.flow_router import FlowRouter, FlowDecision
from app.services.ai.user_rules import UserRulesService
from app.services.ai.explainability import ExplainabilityService
from app.core.db.database import SessionLocal

logger = logging.getLogger(__name__)


# ============================================================================
# SINGLETON INSTANCES (Cached)
# ============================================================================

_flow_router_instance: Optional[FlowRouter] = None


def get_flow_router() -> FlowRouter:
    """
    Get or create singleton FlowRouter instance.
    
    EN: Provides cached FlowRouter instance for dependency injection.
    VI: Cung cấp phiên bản FlowRouter đã được lưu vào bộ nhớ cache.
    """
    global _flow_router_instance
    if _flow_router_instance is None:
        _flow_router_instance = FlowRouter()
        logger.info("Initialized FlowRouter singleton instance")
    return _flow_router_instance


# ============================================================================
# DEPENDENCY INJECTION FUNCTIONS (FastAPI Compatible)
# ============================================================================

def get_user_rules_service(db: Session = None) -> UserRulesService:
    """
    Get UserRulesService for current request.
    
    EN: Used as FastAPI dependency for accessing user workflow rules.
    VI: Được sử dụng làm phụ thuộc FastAPI để truy cập các quy tắc luồng công việc người dùng.
    
    Args:
        db: SQLAlchemy session (injected by FastAPI)
    
    Returns:
        UserRulesService instance
    """
    if db is None:
        db = SessionLocal()
    return UserRulesService(db)


def get_explainability_service() -> ExplainabilityService:
    """
    Get ExplainabilityService for current request.
    
    EN: Used as FastAPI dependency for attaching explanations to responses.
    VI: Được sử dụng làm phụ thuộc FastAPI để đính kèm giải thích vào phản hồi.
    
    Returns:
        ExplainabilityService instance (stateless)
    """
    return ExplainabilityService()


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def detect_uc_from_request(
    request_data: Dict[str, Any],
    flow_router: Optional[FlowRouter] = None,
    user_rules_service: Optional[UserRulesService] = None,
) -> FlowDecision:
    """
    Detect Use Case type from incoming request.
    
    EN: Comprehensive detection including automatic + user overrides.
    VI: Phát hiện toàn diện bao gồm tự động + ghi đè người dùng.
    
    Args:
        request_data: API request payload (dict-like)
        flow_router: Optional FlowRouter instance (will get singleton if None)
        user_rules_service: Optional UserRulesService (will skip overrides if None)
    
    Returns:
        FlowDecision with selected UC and confidence
    """
    
    if flow_router is None:
        flow_router = get_flow_router()
    
    # Step 1: Find matching user rule (if service available)
    user_override = None
    if user_rules_service:
        user_override = user_rules_service.get_matching_rule(request_data)
        if user_override:
            user_rules_service.apply_rule(user_override)
    
    # Step 2: Automatic UC detection with override
    decision = flow_router.detect_uc(request_data, user_override)
    
    logger.info(
        f"UC detected: {decision.selected_uc.value}",
        extra={
            "confidence": decision.confidence.value,
            "confidence_score": decision.confidence_score,
            "user_override": decision.user_override_applied,
        }
    )
    
    return decision


def attach_ai_decision_to_response(
    response_data: Dict[str, Any],
    flow_decision: FlowDecision,
    explainability_service: Optional[ExplainabilityService] = None,
    user_id: Optional[str] = None,
    request_id: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Attach AI decision explanation to API response.
    
    EN: Adds ai_decision field to response and logs via audit_logger.
    VI: Thêm trường ai_decision vào phản hồi và ghi nhật ký qua audit_logger.
    
    Args:
        response_data: Original API response
        flow_decision: FlowDecision from UC detection
        explainability_service: Optional ExplainabilityService (will get new if None)
        user_id: Optional user ID for audit logging
        request_id: Optional trace/request ID
    
    Returns:
        Response with ai_decision explanation attached
    """
    
    if explainability_service is None:
        explainability_service = get_explainability_service()
    
    response_with_explanation = explainability_service.attach_explanation_to_response(
        response_data=response_data,
        flow_decision=flow_decision,
        user_id=user_id,
        request_id=request_id,
    )
    
    return response_with_explanation


# ============================================================================
# USAGE EXAMPLE (For Router Integration)
# ============================================================================

"""
Example integration in a UC router:

from app.core.flow_router_integration import (
    detect_uc_from_request,
    attach_ai_decision_to_response,
)

@router.post("/register")
async def register_business(
    request: UC01RegistrationRequest,
    db: Session = Depends(get_db),
    x_user_id: Optional[str] = Header(None),
    x_request_id: Optional[str] = Header(None),
) -> UC01RegistrationResponse:
    
    # Step 1: Detect UC type
    flow_decision = detect_uc_from_request(
        request_data=request.dict(),
        user_rules_service=get_user_rules_service(db),
    )
    
    # Step 2: Process request (existing logic)
    response = UC01RegistrationResponse(...)
    
    # Step 3: Attach explanation
    response_dict = response.dict()
    response_with_explanation = attach_ai_decision_to_response(
        response_data=response_dict,
        flow_decision=flow_decision,
        user_id=x_user_id,
        request_id=x_request_id,
    )
    
    return response_with_explanation
"""
