# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/core/config.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): functools, pydantic_settings, pydantic
# Imports (VI): functools, pydantic_settings, pydantic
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
File: services/business-licensing-service/app/core/config.py
Purpose: Configuration settings for business licensing service
EN: Application settings for database connection and service metadata.
VI: Thiết lập ứng dụng cho kết nối cơ sở dữ liệu và siêu dữ liệu dịch vụ.
"""

# WHY (EN): lru_cache caches the constructed Settings instance to avoid re-reading env on each call.
# WHY (VI): lru_cache lưu trữ instance Settings đã tạo để tránh đọc lại biến môi trường mỗi lần gọi.
from functools import lru_cache

# WHY (EN): BaseSettings reads environment variables; SettingsConfigDict configures env behavior.
# WHY (VI): BaseSettings đọc biến môi trường; SettingsConfigDict cấu hình hành vi cho việc đọc biến.
from pydantic_settings import BaseSettings, SettingsConfigDict

# WHY (EN): Field adds defaults and descriptions to individual settings for clarity.
# WHY (VI): Field thêm giá trị mặc định và mô tả cho từng thiết lập để rõ ràng.
from pydantic import Field, field_validator, model_validator


class Settings(BaseSettings):
    """
    EN: Application settings for business licensing service.
    - DOES: Provide database URL, service name, version, and operational parameters
    - MUST NOT: Handle JWT verification, authentication, or authorization logic
    - Boundary: Pure configuration only; no network, cryptographic, or FastAPI dependencies

    VI: Thiết lập ứng dụng cho dịch vụ cấp phép kinh doanh.
    - LÀM: Cung cấp URL cơ sở dữ liệu, tên dịch vụ, phiên bản, và tham số hoạt động
    - KHÔNG: Xử lý xác minh JWT, xác thực, hoặc logic phân quyền
    - Ranh giới: Chỉ cấu hình thuần; không phụ thuộc mạng, mật mã, hoặc FastAPI
    """

    # Environment / runtime
    ENV: str = Field(
        "development",
        description="Runtime environment: development or production",
    )
    PORT: int = Field(
        8000,
        ge=1,
        le=65535,
        description="Service port; must be valid TCP port",
    )
    TRUST_PROXY_HEADERS: bool = Field(
        True,
        description="Trust X-Forwarded-* headers when behind proxy",
    )
    SECURE_COOKIES: bool = Field(
        False,
        description="Set secure flag on cookies (should be True in production behind HTTPS)",
    )
    ALLOWED_ORIGINS: str = Field(
        "*",
        description="Comma-separated origins; must be non-empty in production",
    )

    # Service metadata
    APP_NAME: str = Field(
        "business-licensing-service",
        description="Service name for identification and logging",
    )
    APP_VERSION: str = Field(
        "1.0.0",
        description="Service version for API documentation",
    )

    # Database configuration
    DATABASE_URL: str = Field(
        "sqlite+aiosqlite:///./business_licensing.db",
        description="Async database connection URL (SQLite for dev, PostgreSQL for prod)",
    )

    # Optional: Database pool settings (for PostgreSQL in production)
    DB_POOL_SIZE: int = Field(
        5,
        description="Database connection pool size",
    )
    DB_MAX_OVERFLOW: int = Field(
        10,
        description="Maximum number of connections that can be created beyond pool_size",
    )

    # Optional: Service operational settings
    LOG_LEVEL: str = Field(
        "INFO",
        description="Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)",
    )

    # AI Procedure Service integration
    AI_PROCEDURE_BASE_URL: str = Field(
        "http://localhost:8003",
        description="Base URL for the AI procedure auxiliary service",
    )

    # HITL configuration
    HITL_ENABLED: bool = Field(
        True,
        description="Toggle Human-in-the-Loop review flow / Bật tắt quy trình rà soát HITL",
    )
    HITL_SLA_MINUTES: int = Field(
        30,
        description="SLA (minutes) for review tasks / SLA (phút) cho nhiệm vụ rà soát",
    )
    HITL_MAX_QUEUE_SIZE: int = Field(
        1000,
        description="Max HITL queue size before overflow / Kích thước hàng đợi HITL tối đa",
    )

    # AI Advisor configuration
    AI_ADVISOR_ENABLED: bool = Field(
        True,
        description="Enable AI advisory (deterministic rules) / Bật tắt tư vấn AI (quy tắc xác định)",
    )
    LLM_ADVISOR_ENABLED: bool = Field(
        False,
        description="Enable LLM advisor (OFF by default, stub mode) / Bật tắt tư vấn LLM (TẮT theo mặc định)",
    )

    # Ingestion & OCR settings
    INGESTION_STORAGE_ROOT: str = Field(
        "data/storage/uploads/legal",
        description="Root storage path for legal uploads (append-only) / Thư mục gốc lưu trữ tệp pháp lý",
    )
    OCR_ENGINE_PRIORITY: str = Field(
        "paddleocr>vietocr>pytesseract",
        description="Priority order of OCR engines (fallback chain) / Thứ tự ưu tiên engine OCR",
    )
    OCR_LANGS: str = Field(
        "vi,en",
        description="Preferred OCR languages (comma-separated) / Ngôn ngữ OCR ưu tiên, cách nhau dấu phẩy",
    )
    OCR_MAX_FILE_MB: int = Field(
        25,
        description="Maximum upload size in MB / Kích thước tệp tối đa (MB)",
    )
    OCR_TIMEOUT_SECONDS: int = Field(
        30,
        description="Per-engine timeout seconds / Giới hạn thời gian mỗi engine (giây)",
    )
    OCR_ENABLE_GPU: bool = Field(
        False,
        description="Enable GPU for OCR engines if available / Bật GPU cho engine OCR nếu sẵn có",
    )

    # Policy Service Integration (Phase 9)
    POLICY_SERVICE_URL: str = Field(
        "http://policy:8000",
        description="Policy service base URL for business validation / URL dịch vụ chính sách",
    )
    POLICY_SERVICE_ENABLED: bool = Field(
        True,
        description="Enable policy validation integration / Bật tắc tích hợp xác thực chính sách",
    )

    # Audit Service Integration (Phase 10)
    AUDIT_SERVICE_URL: str = Field(
        "http://audit:8000",
        description="Audit service base URL for compliance tracking / URL dịch vụ kiểm toán",
    )
    AUDIT_SERVICE_ENABLED: bool = Field(
        True,
        description="Enable audit service integration / Bật tắc tích hợp dịch vụ kiểm toán",
    )

    # Audit & Logging configuration
    AUDIT_LOG_PATH: str = Field(
        "logs/audit",
        description="Path to append-only audit logs directory / Đường dẫn thư mục nhật ký kiểm toán chỉ-thêm",
    )
    AUDIT_RETENTION_DAYS: int = Field(
        90,
        description="Audit log retention (days) / Lưu trữ nhật ký kiểm toán (ngày)",
    )
    AUDIT_ROTATION_DAILY: bool = Field(
        True,
        description="Rotate audit logs daily (daily files) / Quay vòng nhật ký kiểm toán hàng ngày",
    )

    # Rate limiting configuration
    RATE_LIMIT_ENABLED: bool = Field(
        True,
        description="Enable production rate limiting / Bật tắt giới hạn tốc độ sản xuất",
    )
    RATE_LIMIT_DECISIONS_PER_SECOND: int = Field(
        100,
        description="Max decisions per second (high RPS) / Quyết định tối đa mỗi giây",
    )
    RATE_LIMIT_REVIEWS_PER_MINUTE: int = Field(
        10,
        description="Max reviews per minute (human-only, low RPS) / Rà soát tối đa mỗi phút",
    )
    RATE_LIMIT_STORE: str = Field(
        "memory",
        description="Rate limit store type: memory, redis / Loại lưu trữ giới hạn tốc độ",
    )

    # Monitoring configuration
    MONITORING_ENABLED: bool = Field(
        True,
        description="Enable metrics collection / Bật tắt thu thập số liệu",
    )

    # Pydantic v2 settings configuration
    model_config = SettingsConfigDict(
        env_prefix="BLS_",         # e.g., BLS_DATABASE_URL, BLS_APP_NAME
        env_file=".env",
        case_sensitive=True,
        extra="ignore",            # ignore unknown env vars (legacy compatibility)
    )

    @property
    def allowed_origins_list(self) -> list[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",") if o.strip()]

    @field_validator("ENV")
    @classmethod
    def validate_env(cls, v: str) -> str:
        allowed = {"development", "production"}
        if v not in allowed:
            raise ValueError("ENV must be one of: development, production")
        return v

    @model_validator(mode="after")
    def validate_production_origins(self) -> "Settings":
        if self.ENV == "production":
            if not self.allowed_origins_list:
                raise ValueError("ALLOWED_ORIGINS must be non-empty in production")
        return self


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """
    EN: Return the cached Settings singleton constructed from environment variables.
    - DOES: Build once and reuse across imports for performance
    - MUST NOT: Perform network, disk access, or I/O operations here
    - Boundary: Pure configuration accessor

    VI: Trả về Settings dạng singleton được cache từ biến môi trường.
    - LÀM: Tạo một lần và dùng lại cho các import để hiệu năng tốt hơn
    - KHÔNG: Thực hiện truy cập mạng, đĩa, hoặc I/O tại đây
    - Ranh giới: Chỉ truy cập cấu hình thuần
    """
    return Settings()