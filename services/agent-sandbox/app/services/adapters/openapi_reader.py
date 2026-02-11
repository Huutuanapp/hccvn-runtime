# ============================================
# File: hccvn-runtime/services/agent-sandbox/app/services/adapters/openapi_reader.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): httpx, json, typing, core.config, core.logging
# Imports (VI): httpx, json, typing, core.config, core.logging
# Functions (EN): none
# Functions (VI): none
# Classes (EN): OpenAPIReader
# Classes (VI): OpenAPIReader
# Variables (EN): logger, settings
# Variables (VI): logger, settings
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/agent-sandbox/app/services/adapters/openapi_reader.py

Purpose (EN):
Adapter to read OpenAPI specification from gateway service
READ-ONLY access - only fetches and parses the spec

Purpose (VI):
Adapter để đọc đặc tả OpenAPI từ dịch vụ gateway
Truy cập CHỈ ĐỌC - chỉ tìm nạp và phân tích spec
"""

import httpx
import json
from typing import Dict, Any, Optional
from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger("openapi-reader")
logger.service = "openapi-reader"

settings = get_settings()


class OpenAPIReader:
    """
    EN: Read-only adapter for OpenAPI specification
    VI: Adapter chỉ đọc cho đặc tả OpenAPI
    """

    def __init__(self):
        """Initialize OpenAPI reader"""
        self.gateway_url = settings.GATEWAY_BASE_URL
        self.spec_cache: Optional[Dict[str, Any]] = None

    async def get_spec(self) -> Dict[str, Any]:
        """
        EN: Fetch OpenAPI spec from gateway (cached)
        VI: Tìm nạp spec OpenAPI từ gateway (đã lưu vào cache)

        Returns:
            OpenAPI 3.1 specification dictionary
        """
        if self.spec_cache is not None:
            return self.spec_cache

        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.gateway_url}/openapi.json",
                    timeout=5.0,
                )
                response.raise_for_status()
                self.spec_cache = response.json()
                logger.info("OpenAPI spec loaded successfully")
                return self.spec_cache
        except Exception as e:
            logger.error(f"Failed to load OpenAPI spec: {e}")
            # EN: Return empty spec on error (sandbox continues)
            # VI: Trả về spec trống khi có lỗi (sandbox tiếp tục)
            return {
                "openapi": "3.1.0",
                "info": {"title": "HCCVN-AI Platform", "version": "1.0.0"},
                "paths": {},
            }

    async def get_endpoints(self) -> list[Dict[str, Any]]:
        """
        EN: Parse OpenAPI spec and return list of endpoints
        VI: Phân tích spec OpenAPI và trả về danh sách endpoint

        Returns:
            List of endpoint definitions with methods, paths, and descriptions
        """
        spec = await self.get_spec()
        endpoints = []

        paths = spec.get("paths", {})
        for path, methods in paths.items():
            for method, details in methods.items():
                if method.upper() in ["GET", "POST", "PUT", "DELETE", "PATCH"]:
                    endpoints.append(
                        {
                            "path": path,
                            "method": method.upper(),
                            "summary": details.get("summary", ""),
                            "description": details.get("description", ""),
                            "tags": details.get("tags", []),
                        }
                    )

        logger.info(f"Loaded {len(endpoints)} endpoints from OpenAPI spec")
        return endpoints

    async def get_endpoint_schema(
        self, path: str, method: str
    ) -> Optional[Dict[str, Any]]:
        """
        EN: Get request/response schema for specific endpoint (READ-ONLY)
        VI: Lấy schema request/response cho endpoint cụ thể (CHỈ ĐỌC)

        Args:
            path: API path
            method: HTTP method (GET, POST, etc.)

        Returns:
            Endpoint schema or None if not found
        """
        spec = await self.get_spec()
        paths = spec.get("paths", {})

        if path in paths and method.lower() in paths[path]:
            return paths[path][method.lower()]

        logger.warning(f"Endpoint {method} {path} not found in OpenAPI spec")
        return None