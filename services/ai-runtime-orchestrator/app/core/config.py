# ============================================
# File: hccvn-runtime/services/ai-runtime-orchestrator/app/core/config.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pydantic_settings, pydantic, typing, os
# Imports (VI): pydantic_settings, pydantic, typing, os
# Functions (EN): get_settings
# Functions (VI): get_settings
# Classes (EN): Settings
# Classes (VI): Settings
# Variables (EN): _settings
# Variables (VI): _settings
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/ai-runtime-orchestrator/app/core/config.py

EN: Configuration management for AI Runtime Orchestrator service.
Loads settings from environment, validates, and provides typed access.

VI: Quản lý cấu hình cho dịch vụ Bộ Điều Phối Thời Gian Chạy AI.
Tải cài đặt từ môi trường, xác thực và cung cấp quyền truy cập có kiểu.

Status: PRODUCTION READY
Authority: docs/AI_RUNTIME_ORCHESTRATOR_DESIGN.md
"""

from pydantic_settings import BaseSettings
from pydantic import Field
from typing import List
import os


class Settings(BaseSettings):
    """
    EN: Application settings loaded from environment.
    
    VI: Cài đặt ứng dụng được tải từ môi trường.
    """
    
    # EN: Service identity
    # VI: Danh tính dịch vụ
    SERVICE_NAME: str = Field(
        default="ai-runtime-orchestrator",
        description="Service name for logging and identification"
    )
    SERVICE_VERSION: str = Field(
        default="1.0.0",
        description="Service semantic version"
    )
    
    # EN: Runtime environment
    # VI: Môi trường thời gian chạy
    ENV: str = Field(
        default="development",
        description="Environment: development, staging, production"
    )
    DEBUG: bool = Field(
        default=False,
        description="Enable debug mode (development only)"
    )
    
    # EN: Server configuration
    # VI: Cấu hình máy chủ
    HOST: str = Field(
        default="0.0.0.0",
        description="Server host address"
    )
    PORT: int = Field(
        default=8010,
        description="Server port number"
    )
    
    # EN: Governance policy version (ISO 8601 date)
    # VI: Phiên bản chính sách quản trị (ngày ISO 8601)
    POLICY_VERSION: str = Field(
        default="2026-01-24",
        description="Current governance policy version (YYYY-MM-DD)"
    )
    
    # EN: Agent execution timeouts (milliseconds)
    # VI: Hết thời gian chờ thực thi agent (mili giây)
    AGENT_TIMEOUT_MS: int = Field(
        default=5000,
        description="Maximum agent execution time in milliseconds"
    )
    
    # EN: Orchestrator configuration
    # VI: Cấu hình bộ điều phối
    ORCHESTRATION_TIMEOUT_MS: int = Field(
        default=15000,
        description="Maximum orchestration timeout in milliseconds"
    )
    
    # EN: Confidence thresholds
    # VI: Ngưỡng tin tưởng
    CONFIDENCE_THRESHOLD_HUMAN_REVIEW: float = Field(
        default=0.70,
        description="Confidence below this triggers human review"
    )
    CONFIDENCE_THRESHOLD_PROPOSE: float = Field(
        default=0.70,
        description="Confidence at or above this allows PROPOSE decision"
    )
    
    # EN: Audit service connection
    # VI: Kết nối dịch vụ kiểm toán
    AUDIT_SERVICE_URL: str = Field(
        default="http://audit-service:8015/audit",
        description="Audit service base URL"
    )
    
    # EN: Policy service connection
    # VI: Kết nối dịch vụ chính sách
    POLICY_SERVICE_URL: str = Field(
        default="http://policy-service:8012/policies",
        description="Policy service base URL"
    )
    
    # EN: Logging configuration
    # VI: Cấu hình ghi nhật ký
    LOG_LEVEL: str = Field(
        default="INFO",
        description="Logging level: DEBUG, INFO, WARNING, ERROR, CRITICAL"
    )
    
    # EN: OpenTelemetry tracing
    # VI: Tracing OpenTelemetry
    OTEL_ENABLED: bool = Field(
        default=True,
        description="Enable OpenTelemetry tracing"
    )
    OTEL_EXPORTER_OTLP_ENDPOINT: str = Field(
        default="http://localhost:4317",
        description="OpenTelemetry collector endpoint"
    )
    
    # EN: CORS configuration
    # VI: Cấu hình CORS
    ALLOWED_ORIGINS: str = Field(
        default="*",
        description="Comma-separated list of allowed CORS origins"
    )
    
    @property
    def allowed_origins_list(self) -> List[str]:
        """EN: Parse CORS origins / VI: Phân tích các nguồn CORS"""
        if self.ALLOWED_ORIGINS == "*":
            return ["*"]
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",")]
    
    class Config:
        """EN: Pydantic settings configuration / VI: Cấu hình cài đặt Pydantic"""
        env_file = ".env"
        case_sensitive = True


def get_settings() -> Settings:
    """
    EN: Get application settings (singleton).
    
    VI: Lấy cài đặt ứng dụng (singleton).
    """
    return Settings()


# EN: Validate settings on load
# VI: Xác thực cài đặt khi tải
_settings = get_settings()

if _settings.ENV == "production":
    if _settings.DEBUG:
        raise ValueError("EN: Debug mode not allowed in production / VI: Chế độ gỡ lỗi không được phép trong sản xuất")
    if _settings.ALLOWED_ORIGINS == "*":
        raise ValueError("EN: ALLOWED_ORIGINS must be restricted in production / VI: ALLOWED_ORIGINS phải bị hạn chế trong sản xuất")