# ============================================
# File: hccvn-runtime/services/gateway-service/app/services/policy_proxy.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): httpx, fastapi, app.core.config, app.core.utils.trace
# Imports (VI): httpx, fastapi, app.core.config, app.core.utils.trace
# Functions (EN): evaluate_policy
# Functions (VI): evaluate_policy
# Classes (EN): none
# Classes (VI): none
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/gateway-service/app/services/policy_proxy.py
"""
Policy Service Proxy (Gateway)

EN:
- Call policy-service to evaluate access decision.
- Gateway does NOT evaluate policy locally.
- Implements retry logic with connection pooling for reliability.

VI:
- Gọi policy-service để lấy quyết định truy cập.
- Gateway KHÔNG tự xử lý policy.
- Triển khai logic thử lại với connection pooling để đảm bảo độ tin cậy.
"""

# EN: Import httpx for async HTTP client with connection pooling
# VI: Import httpx cho HTTP client bất đồng bộ với connection pooling
import httpx

# EN: Import FastAPI exception types for error handling
# VI: Import các kiểu exception FastAPI để xử lý lỗi
from fastapi import HTTPException, status

# EN: Import application settings for service URLs and timeouts
# VI: Import cài đặt ứng dụng cho URL dịch vụ và timeout
from app.core.config import get_settings

# EN: Import trace header constant for distributed tracing
# VI: Import hằng số trace header cho distributed tracing
from app.core.utils.trace import TRACE_HEADER


async def evaluate_policy(
    *,
    user_id: str,
    roles: list[str],
    action: str,
    resource: str,
    attributes: dict,
    trace_id: str | None = None,
):
    """
    Evaluate access policy via policy-service HTTP call.
    
    EN:
    - Sends authorization request to policy-service
    - Implements 2-attempt retry with connection reuse
    - Preserves AsyncClient across retries for connection pooling
    - Returns policy decision or raises HTTPException on failure
    
    VI:
    - Gửi yêu cầu ủy quyền đến policy-service
    - Triển khai thử lại 2 lần với tái sử dụng kết nối
    - Giữ AsyncClient qua các lần thử để dùng connection pooling
    - Trả về quyết định policy hoặc raise HTTPException khi lỗi
    
    Args:
        user_id: User identifier for authorization
        roles: List of user roles (e.g., ["RECEIVER", "REVIEWER"])
        action: Action being performed (e.g., "read", "write")
        resource: Resource being accessed (e.g., "/api/requests/123")
        attributes: Additional context attributes for policy evaluation
        trace_id: Optional distributed tracing ID
    
    Returns:
        dict: Policy decision from policy-service (e.g., {"allowed": true})
    
    Raises:
        HTTPException: 502 Bad Gateway if policy-service unavailable after retries
    """
    settings = get_settings()

    # EN: Build policy evaluation payload with subject, action, resource, and context
    # VI: Xây dựng payload đánh giá policy với subject, action, resource và context
    payload = {
        "subject": {
            "user_id": user_id,
            "roles": roles,
        },
        "action": action,
        "resource": resource,
        "attributes": attributes,
        "trace_id": trace_id,
    }

    # EN: Prepare headers for distributed tracing (if trace_id provided)
    # VI: Chuẩn bị headers cho distributed tracing (nếu có trace_id)
    headers = {}
    if trace_id:
        headers[TRACE_HEADER] = trace_id

    # EN: Policy service endpoint URL from configuration
    # VI: URL endpoint của policy service từ cấu hình
    url = f"{settings.POLICY_SERVICE_BASE_URL}/evaluate/"
    last_err = None
    
    # EN: Retry loop with 2 attempts; AsyncClient OUTSIDE loop preserves connection pooling
    # VI: Vòng lặp thử lại 2 lần; AsyncClient Ở NGOÀI vòng lặp giữ connection pooling
    # EN: Timeout configured via settings.REQUEST_TIMEOUT_SECONDS (default: 30s)
    # VI: Timeout được cấu hình qua settings.REQUEST_TIMEOUT_SECONDS (mặc định: 30s)
    async with httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT_SECONDS) as client:
        for attempt in range(2):
            try:
                # EN: POST request to policy service with payload and trace headers
                # VI: Gửi POST request đến policy service với payload và trace headers
                resp = await client.post(url, json=payload, headers=headers)
                resp.raise_for_status()
                
                # EN: Return policy decision on successful response
                # VI: Trả về quyết định policy khi response thành công
                return resp.json()
            except (httpx.RequestError, httpx.HTTPStatusError) as exc:
                # EN: Capture error for final exception if all retries fail
                # VI: Lưu lỗi để raise exception cuối cùng nếu tất cả lần thử thất bại
                last_err = exc
                if attempt == 0:
                    # EN: First attempt failed, continue to retry
                    # VI: Lần thử đầu thất bại, tiếp tục thử lại
                    continue
                # EN: Last attempt failed, exit loop
                # VI: Lần thử cuối thất bại, thoát vòng lặp
                break
    
    # EN: All retries exhausted, raise 502 Bad Gateway with original error
    # VI: Đã hết số lần thử, raise 502 Bad Gateway với lỗi gốc
    raise HTTPException(
        status_code=status.HTTP_502_BAD_GATEWAY,
        detail="Policy service unavailable",
    ) from last_err
