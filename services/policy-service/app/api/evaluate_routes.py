# ============================================
# File: hccvn-runtime/services/policy-service/app/api/evaluate_routes.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, app.schemas.evaluate_request, app.schemas.evaluate_response, app.services.engine.policy_context, app.services.engine.policy_engine, app.services.loader.policy_loader
# Imports (VI): fastapi, app.schemas.evaluate_request, app.schemas.evaluate_response, app.services.engine.policy_context, app.services.engine.policy_engine, app.services.loader.policy_loader
# Functions (EN): evaluate
# Functions (VI): evaluate
# Classes (EN): none
# Classes (VI): none
# Variables (EN): router
# Variables (VI): router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/policy-service/app/api/evaluate_routes.py
"""
Policy evaluation API.
"""
from fastapi import APIRouter
from app.schemas.evaluate_request import EvaluateRequest
from app.schemas.evaluate_response import EvaluateResponse
from app.services.engine.policy_context import PolicyContext
from app.services.engine.policy_engine import PolicyEngine
from app.services.loader.policy_loader import get_policies

router = APIRouter(prefix="/evaluate", tags=["Policy"])

@router.post("/", response_model=EvaluateResponse)
async def evaluate(req: EvaluateRequest):
    rules, version = await get_policies()
    engine = PolicyEngine(rules, version)

    ctx = PolicyContext(
        user_id=req.subject.user_id,
        roles=req.subject.roles,
        action=req.action,
        resource=req.resource,
        attributes=req.attributes,
    )
    result = engine.evaluate(ctx)
    return EvaluateResponse(
        decision=result.decision,
        reason=result.reason,
        policy_version=result.policy_version,
    )
