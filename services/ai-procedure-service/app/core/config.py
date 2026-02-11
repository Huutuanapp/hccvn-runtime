# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/core/config.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pydantic_settings, pydantic, typing, pathlib
# Imports (VI): pydantic_settings, pydantic, typing, pathlib
# Functions (EN): none
# Functions (VI): none
# Classes (EN): Settings
# Classes (VI): Settings
# Variables (EN): settings
# Variables (VI): settings
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/ai-procedure-service/app/core/config.py

Purpose (EN):
Configuration management for AI Procedure Service using Pydantic Settings.
Loads environment variables and provides centralized configuration access.

Purpose (VI):
Quản lý cấu hình cho Dịch vụ Xử lý Thủ tục AI sử dụng Pydantic Settings.
Tải biến môi trường và cung cấp truy cập cấu hình tập trung.

Status: NEW FILE
"""

# Import: pydantic_settings.BaseSettings - Configuration management with environment variable loading
from pydantic_settings import BaseSettings, SettingsConfigDict
# Import: pydantic - Field validation and metadata
from pydantic import Field, field_validator
# Import: typing - Type hints for Python
from typing import Optional
# Import: pathlib.Path - Object-oriented filesystem paths
from pathlib import Path


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    Purpose (EN):
    Central configuration for AI Procedure Service. All settings are loaded
    from environment variables with sensible defaults.
    
    Purpose (VI):
    Cấu hình trung tâm cho Dịch vụ Xử lý Thủ tục AI. Tất cả cài đặt được tải
    từ biến môi trường với giá trị mặc định hợp lý.
    """
    
    # =============================================================================
    # SERVICE CONFIGURATION
    # =============================================================================
    SERVICE_NAME: str = "ai-procedure-service"
    SERVICE_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    API_V1_PREFIX: str = "/api/v1"
    DEBUG: bool = True
    
    # =============================================================================
    # SERVER CONFIGURATION
    # =============================================================================
    HOST: str = "0.0.0.0"
    PORT: int = 8003
    
    # =============================================================================
    # DATABASE CONFIGURATION
    # =============================================================================
    DATABASE_URL: str = "sqlite:///./ai_procedure.db"
    DATABASE_POOL_SIZE: int = 5
    DATABASE_MAX_OVERFLOW: int = 10
    DATABASE_ECHO: bool = False
    
    # =============================================================================
    # FILE STORAGE CONFIGURATION
    # =============================================================================
    UPLOAD_DIR: Path = Path("./data/uploads")
    STORAGE_DIR: Path = Path("./data/storage")
    MAX_UPLOAD_SIZE: int = 10485760  # 10MB
    # EN: Comma-separated file extensions (e.g., "pdf,docx,png")
    # VI: Các phần mở rộng tệp được phân tách bằng dấu phẩy
    ALLOWED_EXTENSIONS: str = "pdf,docx,doc,png,jpg,jpeg"
    
    # =============================================================================
    # AI/ML CONFIGURATION (PLACEHOLDER)
    # =============================================================================
    AI_MODEL_PATH: Path = Path("./data/models")
    OCR_ENABLED: bool = False
    NLP_ENABLED: bool = False
    ML_CONFIDENCE_THRESHOLD: float = 0.7
    DOCUMENT_ANALYSIS_TIMEOUT: int = 30
    MAX_PAGES_PER_DOCUMENT: int = 50
    CLASSIFICATION_CONFIDENCE_MIN: float = 0.6
    
    # =============================================================================
    # SERVICE INTEGRATION
    # =============================================================================
    BUSINESS_LICENSING_SERVICE_URL: str = "http://localhost:8002"
    AUTH_SERVICE_URL: str = "http://localhost:8001"
    GATEWAY_SERVICE_URL: str = "http://localhost:8000"
    SERVICE_API_KEY: Optional[str] = None
    
    # =============================================================================
    # SECURITY CONFIGURATION
    # =============================================================================
    SECRET_KEY: str = "your-secret-key-change-in-production-min-32-chars"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS Settings
    # EN: Comma-separated allowed origins (e.g., "http://localhost:3000,http://localhost:8000")
    # VI: Các nguồn được phép được phân tách bằng dấu phẩy
    ALLOWED_ORIGINS: str = "http://localhost:5173,http://localhost:3000,http://localhost:8000"
    # EN: Comma-separated HTTP methods
    # VI: Các phương thức HTTP được phân tách bằng dấu phẩy
    ALLOWED_METHODS: str = "GET,POST,PUT,DELETE,PATCH"
    # EN: Comma-separated allowed headers
    # VI: Các header được phép được phân tách bằng dấu phẩy
    ALLOWED_HEADERS: str = "*"
    
    # =============================================================================
    # LOGGING CONFIGURATION
    # =============================================================================
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    LOG_FILE: Optional[Path] = None
    
    # =============================================================================
    # WORKFLOW CONFIGURATION
    # =============================================================================
    WORKFLOW_MAX_STEPS: int = 20
    WORKFLOW_CACHE_TTL: int = 3600  # 1 hour
    
    # =============================================================================
    # LEGAL MAPPING CONFIGURATION
    # =============================================================================
    LEGAL_DATABASE_VERSION: str = "2025.1"
    LEGAL_UPDATE_CHECK_INTERVAL: int = 86400  # 24 hours
    
    # =============================================================================
    # MONITORING & OBSERVABILITY
    # =============================================================================
    ENABLE_METRICS: bool = True
    METRICS_PORT: int = 9003
    HEALTH_CHECK_INTERVAL: int = 60
    
    # =============================================================================
    # RATE LIMITING
    # =============================================================================
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_PER_MINUTE: int = 100
    RATE_LIMIT_BURST: int = 20
    
    # =============================================================================
    # DEVELOPMENT SETTINGS
    # =============================================================================
    SHOW_DETAILED_ERRORS: bool = True
    ENABLE_SWAGGER_UI: bool = True
    ENABLE_REDOC: bool = True
    
    # EN: Computed properties to parse comma-separated strings into lists
    # VI: Thuộc tính được tính toán để phân tích chuỗi được phân tách thành danh sách
    @property
    def allowed_extensions_list(self) -> list[str]:
        """
        EN: Parse ALLOWED_EXTENSIONS into a list.
        VI: Phân tích ALLOWED_EXTENSIONS thành danh sách.
        """
        return [ext.strip().lower() for ext in self.ALLOWED_EXTENSIONS.split(",") if ext.strip()]
    
    @property
    def allowed_origins_list(self) -> list[str]:
        """
        EN: Parse ALLOWED_ORIGINS into a list.
        VI: Phân tích ALLOWED_ORIGINS thành danh sách.
        """
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",") if origin.strip()]
    
    @property
    def allowed_methods_list(self) -> list[str]:
        """
        EN: Parse ALLOWED_METHODS into a list.
        VI: Phân tích ALLOWED_METHODS thành danh sách.
        """
        return [method.strip().upper() for method in self.ALLOWED_METHODS.split(",") if method.strip()]
    
    @property
    def allowed_headers_list(self) -> list[str]:
        """
        EN: Parse ALLOWED_HEADERS into a list.
        VI: Phân tích ALLOWED_HEADERS thành danh sách.
        """
        if self.ALLOWED_HEADERS.strip() == "*":
            return ["*"]
        return [header.strip() for header in self.ALLOWED_HEADERS.split(",") if header.strip()]
    
    class Config:
        """
        Pydantic configuration.
        
        Purpose (EN):
        Configure how Pydantic loads settings from environment.
        
        Purpose (VI):
        Cấu hình cách Pydantic tải cài đặt từ môi trường.
        """
        env_file = ".env"
        case_sensitive = True
        
    def ensure_directories(self) -> None:
        """
        Create required directories if they don't exist.
        
        Purpose (EN):
        Ensures all required directories for file storage exist.
        Creates them with appropriate permissions if missing.
        
        Purpose (VI):
        Đảm bảo tất cả thư mục cần thiết cho lưu trữ file tồn tại.
        Tạo chúng với quyền phù hợp nếu thiếu.
        
        Side Effects:
        - Creates directories on filesystem
        - Sets directory permissions to 0o755
        """
        for directory in [self.UPLOAD_DIR, self.STORAGE_DIR, self.AI_MODEL_PATH]:
            directory.mkdir(parents=True, exist_ok=True)
            directory.chmod(0o755)


# Global settings instance
# Purpose (EN): Singleton settings object accessible throughout the application
# Purpose (VI): Đối tượng cài đặt singleton có thể truy cập trong toàn ứng dụng
settings = Settings()

# Ensure required directories exist on startup
settings.ensure_directories()