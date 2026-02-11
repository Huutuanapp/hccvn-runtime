# ============================================
# File: hccvn-runtime/services/agent-sandbox/app/services/adapters/audit_reader.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): httpx, typing, core.config, core.logging
# Imports (VI): httpx, typing, core.config, core.logging
# Functions (EN): none
# Functions (VI): none
# Classes (EN): AuditReader
# Classes (VI): AuditReader
# Variables (EN): logger, settings
# Variables (VI): logger, settings
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/agent-sandbox/app/services/adapters/audit_reader.py

Purpose (EN):
Adapter to read audit logs from user service
READ-ONLY access - only fetches and filters audit records

Purpose (VI):
Adapter để đọc nhật ký kiểm toán từ dịch vụ người dùng
Truy cập CHỈ ĐỌC - chỉ tìm nạp và lọc bản ghi kiểm toán
"""

import httpx
from typing import Dict, Any, Optional, List
from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger("audit-reader")
logger.service = "audit-reader"

settings = get_settings()


class AuditReader:
    """
    EN: Read-only adapter for audit logs
    VI: Adapter chỉ đọc cho nhật ký kiểm toán
    """

    def __init__(self):
        """Initialize audit reader"""
        self.service_url = settings.AUDIT_SERVICE_URL

    async def get_audit_logs(
        self, user_id: Optional[str] = None, action: Optional[str] = None, limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        EN: Fetch audit logs from user service (READ-ONLY, filtered)
        VI: Tìm nạp nhật ký kiểm toán từ dịch vụ người dùng (CHỈ ĐỌC, được lọc)

        Args:
            user_id: Filter by user ID
            action: Filter by action type
            limit: Maximum number of logs to return

        Returns:
            List of audit log records
        """
        try:
            params = {"limit": min(limit, 500)}  # EN: Limit to 500 max / VI: Giới hạn tối đa 500
            if user_id:
                params["user_id"] = user_id
            if action:
                params["action"] = action

            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.service_url}/api/audit/logs",
                    params=params,
                    timeout=5.0,
                )
                response.raise_for_status()
                logs = response.json()

                logger.info(f"Fetched {len(logs.get('items', []))} audit logs")
                return logs.get("items", [])

        except Exception as e:
            logger.error(f"Failed to fetch audit logs: {e}")
            return []

    async def get_user_activities(self, user_id: str) -> List[Dict[str, Any]]:
        """
        EN: Get all activities for a specific user (READ-ONLY)
        VI: Lấy tất cả hoạt động cho người dùng cụ thể (CHỈ ĐỌC)

        Args:
            user_id: User ID to query

        Returns:
            List of user activity records
        """
        logger.info(f"Fetching activities for user {user_id}")
        return await self.get_audit_logs(user_id=user_id)

    async def get_action_summary(self) -> Dict[str, int]:
        """
        EN: Get summary of actions performed in audit logs (READ-ONLY)
        VI: Lấy tóm tắt các hành động được thực hiện trong nhật ký kiểm toán (CHỈ ĐỌC)

        Returns:
            Dictionary with action types and counts
        """
        try:
            logs = await self.get_audit_logs(limit=1000)
            summary = {}

            for log in logs:
                action = log.get("action", "unknown")
                summary[action] = summary.get(action, 0) + 1

            logger.info(f"Action summary: {summary}")
            return summary

        except Exception as e:
            logger.error(f"Failed to compute action summary: {e}")
            return {}