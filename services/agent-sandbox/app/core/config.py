# ============================================
# File: hccvn-runtime/services/agent-sandbox/app/core/config.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): functools, pydantic, pydantic_settings
# Imports (VI): functools, pydantic, pydantic_settings
# Functions (EN): get_settings
# Functions (VI): get_settings
# Classes (EN): Settings
# Classes (VI): Settings
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/agent-sandbox/app/core/config.py

Purpose (EN):
Configuration module for agent-sandbox service
Inherits base settings from gateway service

Purpose (VI):
Mô-đun cấu hình cho dịch vụ agent-sandbox
Kế thừa cài đặt cơ bản từ dịch vụ gateway
"""

from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Agent Sandbox Configuration"""

    APP_NAME: str = Field("agent-sandbox", description="Service name")
    APP_VERSION: str = Field("0.1.0", description="Service version")
    ENV: str = Field("development", description="Runtime environment")

    # EN: Service ports
    # VI: Cổng dịch vụ
    PORT: int = Field(8004, description="Agent sandbox listen port")

    # EN: CORS configuration
    # VI: Cấu hình CORS
    ALLOWED_ORIGINS: str = Field(
        "http://localhost:3000,http://localhost:8000",
        description="Comma-separated list of allowed CORS origins",
    )

    # EN: Upstream gateway URL for OpenAPI spec fetching
    # VI: URL gateway hạ lưu để tìm nạp spec OpenAPI
    GATEWAY_BASE_URL: str = Field(
        "http://localhost:8000",
        description="Gateway service base URL (for reading OpenAPI spec)",
    )

    # EN: Audit service URL for reading audit logs
    # VI: URL dịch vụ kiểm toán để đọc nhật ký kiểm toán
    AUDIT_SERVICE_URL: str = Field(
        "http://localhost:8082",
        description="User service base URL (for reading audit logs)",
    )

    # EN: Sandbox mode settings
    # VI: Cài đặt chế độ sandbox
    SANDBOX_READ_ONLY: bool = Field(
        True,
        description="Always true - sandbox is read-only",
    )
    SANDBOX_NO_BLOCKING: bool = Field(
        True,
        description="Always true - sandbox does not block requests",
    )

    @property
    def allowed_origins_list(self) -> list[str]:
        """
        EN: Parse comma-separated ALLOWED_ORIGINS into a list.
        VI: Phân tích ALLOWED_ORIGINS được phân tách bằng dấu phẩy thành danh sách.
        """
        if not self.ALLOWED_ORIGINS.strip():
            return []
        return [
            origin.strip()
            for origin in self.ALLOWED_ORIGINS.split(",")
            if origin.strip() and origin.strip() != "*"
        ]

    model_config = SettingsConfigDict(
        env_prefix="SANDBOX_",
        env_file=".env",
        case_sensitive=True,
        extra="ignore",
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """
    EN: Return a cached Settings instance initialized from environment.
    VI: Trả về thể hiện Settings đã được cache khởi tạo từ môi trường.
    """
    return Settings()  # type: ignore[call-arg]