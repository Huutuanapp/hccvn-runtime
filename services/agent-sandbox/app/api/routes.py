# ============================================
# File: hccvn-runtime/services/agent-sandbox/app/api/routes.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, typing, pydantic, adapters.openapi_reader, adapters.audit_reader, handlers.decision_simulator, core.logging
# Imports (VI): fastapi, typing, pydantic, adapters.openapi_reader, adapters.audit_reader, handlers.decision_simulator, core.logging
# Functions (EN): get_openapi_reader, get_audit_reader, get_decision_simulator, get_openapi_spec, list_endpoints, get_endpoint_details, get_audit_logs, get_user_activities, get_action_summary, simulate_approval, simulate_rejection, simulate_route, get_decision_history, get_sandbox_status
# Functions (VI): get_openapi_reader, get_audit_reader, get_decision_simulator, get_openapi_spec, list_endpoints, get_endpoint_details, get_audit_logs, get_user_activities, get_action_summary, simulate_approval, simulate_rejection, simulate_route, get_decision_history, get_sandbox_status
# Classes (EN): ApprovalSimulationRequest, RejectionSimulationRequest, RouteSimulationRequest, EndpointInfo
# Classes (VI): ApprovalSimulationRequest, RejectionSimulationRequest, RouteSimulationRequest, EndpointInfo
# Variables (EN): logger, router
# Variables (VI): logger, router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/agent-sandbox/app/api/routes.py

Purpose (EN):
API routes for agent sandbox
Provides endpoints for:
- Reading OpenAPI specification
- Reading audit logs
- Simulating decisions (no effects on real system)

Purpose (VI):
Các route API cho sandbox agent
Cung cấp các endpoint để:
- Đọc đặc tả OpenAPI
- Đọc nhật ký kiểm toán
- Mô phỏng quyết định (không ảnh hưởng đến hệ thống thực)
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional, Dict, Any, List
from pydantic import BaseModel

from app.services.adapters.openapi_reader import OpenAPIReader
from app.services.adapters.audit_reader import AuditReader
from app.services.handlers.decision_simulator import DecisionSimulator
from app.core.logging import get_logger

logger = get_logger("sandbox-routes")
logger.service = "sandbox-routes"

router = APIRouter()

# EN: Per-request factories (no shared mutable state across requests)
# VI: Tạo mới mỗi request để tránh trạng thái chia sẻ


def get_openapi_reader() -> OpenAPIReader:
    """Factory: fresh OpenAPIReader (cache lifetime = request)."""
    return OpenAPIReader()


def get_audit_reader() -> AuditReader:
    """Factory: fresh AuditReader (stateless)."""
    return AuditReader()


def get_decision_simulator() -> DecisionSimulator:
    """Factory: fresh DecisionSimulator (no shared log)."""
    return DecisionSimulator()


# ========== REQUEST/RESPONSE MODELS ==========


class ApprovalSimulationRequest(BaseModel):
    """EN: Request to simulate an approval decision"""

    entity_type: str
    entity_id: str
    context: Optional[Dict[str, Any]] = None


class RejectionSimulationRequest(BaseModel):
    """EN: Request to simulate a rejection decision"""

    entity_type: str
    entity_id: str
    reason: Optional[str] = None
    context: Optional[Dict[str, Any]] = None


class RouteSimulationRequest(BaseModel):
    """EN: Request to simulate a routing decision"""

    entity_type: str
    entity_id: str
    available_routes: List[str]
    context: Optional[Dict[str, Any]] = None


class EndpointInfo(BaseModel):
    """EN: Information about an API endpoint"""

    path: str
    method: str
    summary: str
    description: str
    tags: List[str]


# ========== OPENAPI SPEC ENDPOINTS ==========


@router.get(
    "/spec",
    tags=["OpenAPI Specification"],
    summary="Read OpenAPI Specification",
    description="EN: Get the current OpenAPI specification (READ-ONLY)\nVI: Lấy đặc tả OpenAPI hiện tại (CHỈ ĐỌC)",
)
async def get_openapi_spec() -> Dict[str, Any]:
    """
    EN: Fetch and return the complete OpenAPI specification
    VI: Tìm nạp và trả về đặc tả OpenAPI hoàn chỉnh

    Returns:
        OpenAPI 3.1 specification object
    """
    try:
        reader = get_openapi_reader()
        spec = await reader.get_spec()
        logger.info("OpenAPI spec retrieved")
        return spec
    except Exception as e:
        logger.error(f"Failed to retrieve OpenAPI spec: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve OpenAPI spec")


@router.get(
    "/endpoints",
    tags=["OpenAPI Specification"],
    summary="List API Endpoints",
    description="EN: Get list of available API endpoints (READ-ONLY)\nVI: Lấy danh sách các endpoint API có sẵn (CHỈ ĐỌC)",
)
async def list_endpoints() -> Dict[str, Any]:
    """
    EN: Get a summary of all available API endpoints
    VI: Lấy tóm tắt về tất cả các endpoint API có sẵn

    Returns:
        Dictionary with list of endpoints
    """
    try:
        reader = get_openapi_reader()
        endpoints = await reader.get_endpoints()
        logger.info(f"Listed {len(endpoints)} endpoints")
        return {
            "total": len(endpoints),
            "endpoints": endpoints,
        }
    except Exception as e:
        logger.error(f"Failed to list endpoints: {e}")
        raise HTTPException(status_code=500, detail="Failed to list endpoints")


@router.get(
    "/endpoints/{path:path}",
    tags=["OpenAPI Specification"],
    summary="Get Endpoint Details",
    description="EN: Get schema for specific endpoint (READ-ONLY)\nVI: Lấy schema cho endpoint cụ thể (CHỈ ĐỌC)",
)
async def get_endpoint_details(
    path: str,
    method: str = Query(..., description="HTTP method (GET, POST, PUT, DELETE, PATCH)"),
) -> Dict[str, Any]:
    """
    EN: Get request/response schema for a specific endpoint
    VI: Lấy schema request/response cho endpoint cụ thể

    Args:
        path: API path (e.g., "/api/procedures")
        method: HTTP method

    Returns:
        Endpoint schema details
    """
    try:
        reader = get_openapi_reader()
        schema = await reader.get_endpoint_schema(f"/{path}", method)
        if schema is None:
            raise HTTPException(status_code=404, detail="Endpoint not found")
        logger.info(f"Retrieved schema for {method} /{path}")
        return {
            "path": f"/{path}",
            "method": method.upper(),
            "schema": schema,
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get endpoint details: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve endpoint details")


# ========== AUDIT LOG ENDPOINTS ==========


@router.get(
    "/audit-logs",
    tags=["Audit Logs"],
    summary="Read Audit Logs",
    description="EN: Get audit logs (READ-ONLY, no modifications)\nVI: Lấy nhật ký kiểm toán (CHỈ ĐỌC, không sửa đổi)",
)
async def get_audit_logs(
    user_id: Optional[str] = Query(None, description="Filter by user ID"),
    action: Optional[str] = Query(None, description="Filter by action type"),
    limit: int = Query(100, ge=1, le=500, description="Maximum number of logs"),
) -> Dict[str, Any]:
    """
    EN: Retrieve audit logs for analysis (READ-ONLY)
    VI: Truy xuất nhật ký kiểm toán để phân tích (CHỈ ĐỌC)

    Args:
        user_id: Optional user ID filter
        action: Optional action type filter
        limit: Max logs to return (1-500)

    Returns:
        List of audit log records
    """
    try:
        reader = get_audit_reader()
        logs = await reader.get_audit_logs(
            user_id=user_id, action=action, limit=limit
        )
        logger.info(f"Retrieved {len(logs)} audit logs")
        return {
            "total": len(logs),
            "logs": logs,
            "read_only": True,
        }
    except Exception as e:
        logger.error(f"Failed to retrieve audit logs: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve audit logs")


@router.get(
    "/user-activities/{user_id}",
    tags=["Audit Logs"],
    summary="Get User Activities",
    description="EN: Get all activities for a user (READ-ONLY)\nVI: Lấy tất cả hoạt động của người dùng (CHỈ ĐỌC)",
)
async def get_user_activities(user_id: str) -> Dict[str, Any]:
    """
    EN: Get all recorded activities for a specific user
    VI: Lấy tất cả hoạt động được ghi lại cho người dùng cụ thể

    Args:
        user_id: User identifier

    Returns:
        List of user activities
    """
    try:
        reader = get_audit_reader()
        activities = await reader.get_user_activities(user_id)
        logger.info(f"Retrieved {len(activities)} activities for user {user_id}")
        return {
            "user_id": user_id,
            "total": len(activities),
            "activities": activities,
            "read_only": True,
        }
    except Exception as e:
        logger.error(f"Failed to retrieve user activities: {e}")
        raise HTTPException(
            status_code=500, detail="Failed to retrieve user activities"
        )


@router.get(
    "/action-summary",
    tags=["Audit Logs"],
    summary="Get Action Summary",
    description="EN: Get summary of actions from audit logs (READ-ONLY)\nVI: Lấy tóm tắt hành động từ nhật ký kiểm toán (CHỈ ĐỌC)",
)
async def get_action_summary() -> Dict[str, Any]:
    """
    EN: Get statistical summary of actions in audit logs
    VI: Lấy tóm tắt thống kê các hành động trong nhật ký kiểm toán

    Returns:
        Dictionary of action types and counts
    """
    try:
        reader = get_audit_reader()
        summary = await reader.get_action_summary()
        logger.info(f"Retrieved action summary: {summary}")
        return {
            "summary": summary,
            "read_only": True,
        }
    except Exception as e:
        logger.error(f"Failed to get action summary: {e}")
        raise HTTPException(status_code=500, detail="Failed to get action summary")


# ========== DECISION SIMULATION ENDPOINTS ==========


@router.post(
    "/simulate/approval",
    tags=["Decision Simulation"],
    summary="Simulate Approval Decision",
    description="EN: Simulate an approval decision (NO EFFECT on real system)\nVI: Mô phỏng quyết định phê duyệt (KHÔNG ảnh hưởng đến hệ thống thực)",
)
async def simulate_approval(request: ApprovalSimulationRequest) -> Dict[str, Any]:
    """
    EN: Simulate approving an entity without affecting the real system
    VI: Mô phỏng phê duyệt một thực thể mà không ảnh hưởng đến hệ thống thực

    IMPORTANT: This is PURE SIMULATION
    - No database writes
    - No state changes
    - For testing/analysis only

    Args:
        request: Approval simulation request

    Returns:
        Simulated decision result
    """
    try:
        simulator = get_decision_simulator()
        decision = await simulator.simulate_approval_decision(
            entity_type=request.entity_type,
            entity_id=request.entity_id,
            context=request.context,
        )
        logger.info(
            f"Simulated approval for {request.entity_type}:{request.entity_id}"
        )
        return {
            "action": decision.action,
            "reasoning": decision.reasoning,
            "confidence": decision.confidence,
            "affected_entities": decision.affected_entities,
            "timestamp": decision.timestamp,
            "simulation_mode": decision.simulation_mode,
        }
    except Exception as e:
        logger.error(f"Failed to simulate approval: {e}")
        raise HTTPException(status_code=500, detail="Failed to simulate approval")


@router.post(
    "/simulate/rejection",
    tags=["Decision Simulation"],
    summary="Simulate Rejection Decision",
    description="EN: Simulate a rejection decision (NO EFFECT on real system)\nVI: Mô phỏng quyết định từ chối (KHÔNG ảnh hưởng đến hệ thống thực)",
)
async def simulate_rejection(request: RejectionSimulationRequest) -> Dict[str, Any]:
    """
    EN: Simulate rejecting an entity without affecting the real system
    VI: Mô phỏng từ chối một thực thể mà không ảnh hưởng đến hệ thống thực

    IMPORTANT: This is PURE SIMULATION
    - No database writes
    - No state changes

    Args:
        request: Rejection simulation request

    Returns:
        Simulated decision result
    """
    try:
        simulator = get_decision_simulator()
        decision = await simulator.simulate_rejection_decision(
            entity_type=request.entity_type,
            entity_id=request.entity_id,
            reason=request.reason,
            context=request.context,
        )
        logger.info(
            f"Simulated rejection for {request.entity_type}:{request.entity_id}"
        )
        return {
            "action": decision.action,
            "reasoning": decision.reasoning,
            "confidence": decision.confidence,
            "affected_entities": decision.affected_entities,
            "timestamp": decision.timestamp,
            "simulation_mode": decision.simulation_mode,
        }
    except Exception as e:
        logger.error(f"Failed to simulate rejection: {e}")
        raise HTTPException(status_code=500, detail="Failed to simulate rejection")


@router.post(
    "/simulate/route",
    tags=["Decision Simulation"],
    summary="Simulate Route Decision",
    description="EN: Simulate a routing decision (NO EFFECT on real system)\nVI: Mô phỏng quyết định định tuyến (KHÔNG ảnh hưởng đến hệ thống thực)",
)
async def simulate_route(request: RouteSimulationRequest) -> Dict[str, Any]:
    """
    EN: Simulate routing an entity to a destination without affecting the real system
    VI: Mô phỏng định tuyến thực thể đến đích mà không ảnh hưởng đến hệ thống thực

    IMPORTANT: This is PURE SIMULATION
    - No database writes
    - No routing is applied

    Args:
        request: Route simulation request

    Returns:
        Simulated decision result
    """
    try:
        simulator = get_decision_simulator()
        decision = await simulator.simulate_route_decision(
            entity_type=request.entity_type,
            entity_id=request.entity_id,
            available_routes=request.available_routes,
            context=request.context,
        )
        logger.info(
            f"Simulated route for {request.entity_type}:{request.entity_id}"
        )
        return {
            "action": decision.action,
            "reasoning": decision.reasoning,
            "confidence": decision.confidence,
            "affected_entities": decision.affected_entities,
            "timestamp": decision.timestamp,
            "simulation_mode": decision.simulation_mode,
        }
    except Exception as e:
        logger.error(f"Failed to simulate route: {e}")
        raise HTTPException(status_code=500, detail="Failed to simulate route")


@router.get(
    "/decision-history",
    tags=["Decision Simulation"],
    summary="Get Decision History",
    description="EN: Get history of simulated decisions (READ-ONLY)\nVI: Lấy lịch sử quyết định được mô phỏng (CHỈ ĐỌC)",
)
async def get_decision_history(
    limit: int = Query(100, ge=1, le=1000, description="Max decisions to return")
) -> Dict[str, Any]:
    """
    EN: Get history of all simulated decisions
    VI: Lấy lịch sử tất cả quyết định được mô phỏng

    Args:
        limit: Maximum number of decisions to return

    Returns:
        List of simulated decisions
    """
    try:
        simulator = get_decision_simulator()
        history = simulator.get_decision_history(limit=limit)
        logger.info(f"Retrieved {len(history)} simulated decisions")
        return {
            "total": len(history),
            "decisions": history,
            "read_only": True,
        }
    except Exception as e:
        logger.error(f"Failed to retrieve decision history: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve decision history")


# ========== STATUS ENDPOINTS ==========


@router.get(
    "/status",
    tags=["Status"],
    summary="Get Sandbox Status",
    description="EN: Get agent sandbox status and capabilities\nVI: Lấy trạng thái và khả năng của sandbox agent",
)
async def get_sandbox_status() -> Dict[str, Any]:
    """
    EN: Get current status and capabilities of the sandbox
    VI: Lấy trạng thái hiện tại và khả năng của sandbox

    Returns:
        Status information
    """
    return {
        "status": "active",
        "sandbox_mode": True,
        "read_only": True,
        "no_request_blocking": True,
        "capabilities": [
            "read_openapi_spec",
            "read_audit_logs",
            "simulate_decisions",
        ],
        "decision_types": ["approval", "rejection", "route"],
    }