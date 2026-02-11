# ============================================
# File: hccvn-runtime/services/user-service/app/core/config.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pydantic_settings, typing, functools, os
# Imports (VI): pydantic_settings, typing, functools, os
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
File: services/user-service/app/core/config.py
Purpose: Configuration management for user service
EN: Environment-driven settings for database, authentication, and service configuration
VI: Cấu hình điều khiển bởi môi trường cho cơ sở dữ liệu, xác thực và cấu hình dịch vụ

ARCHITECTURE:
- JWT validation only (NO token issuing)
- user_id extracted from JWT token
- PostgreSQL required (NO sqlite)
- Alembic enabled for migrations
"""

from pydantic_settings import BaseSettings
from typing import Optional
from functools import lru_cache
import os


class Settings(BaseSettings):
    """
    User service configuration.
    
    EN: All sensitive values MUST come from environment variables.
    VI: Tất cả giá trị nhạy cảm PHẢI đến từ biến môi trường.
    """
    
    # ========== APPLICATION ==========
    # EN: Application name and version for documentation
    # VI: Tên ứng dụng và phiên bản cho tài liệu
    APP_NAME: str = "HCCVN-AI User Service"
    APP_VERSION: str = "1.0.0"
    ENV: str = "development"  # development | staging | production
    PORT: int = 8081
    DEBUG: bool = False
    
    # ========== DATABASE ==========
    # EN: Individual PostgreSQL connection parameters
    # VI: Các tham số kết nối PostgreSQL riêng lẻ
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "hccvn_users"
    POSTGRES_USER: str = "hccvn_user"
    POSTGRES_PASSWORD: str = ""
    
    # EN: SQLAlchemy database connection URL
    # VI: URL kết nối cơ sở dữ liệu SQLAlchemy
    DATABASE_URL: Optional[str] = None
    """
    Format: postgresql+psycopg2://user:password@host:port/database
    
    Examples:
    - Local: postgresql+psycopg2://hccvn_user:password@localhost:5432/hccvn_users
    - Docker: postgresql+psycopg2://hccvn_user:password@postgres:5432/hccvn_users
    """
    
    # ========== JWT VALIDATION ==========
    # EN: Public key for JWT verification (from auth-service)
    # VI: Khóa công khai để xác minh JWT (từ auth-service)
    JWT_PUBLIC_KEY: str = "your-public-key-from-auth-service"
    """
    EN: JWT public key for validating tokens from auth-service.
        Extract from auth-service deployment.
    VI: Khóa công khai JWT để xác thực token từ auth-service.
        Trích xuất từ triển khai auth-service.
    """
    
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30  # 30 minutes
    
    # ========== CORS ==========
    # EN: CORS disabled - gateway handles cross-origin
    # VI: CORS bị vô hiệu hóa - gateway xử lý cross-origin
    CORS_ORIGINS: list = []
    
    @property
    def get_database_url(self) -> str:
        """
        EN: Get the database URL, constructing from POSTGRES_* if DATABASE_URL not set
        VI: Lấy URL cơ sở dữ liệu, xây dựng từ POSTGRES_* nếu DATABASE_URL không được đặt
        """
        if self.DATABASE_URL:
            return self.DATABASE_URL
        
        if not self.POSTGRES_PASSWORD:
            raise ValueError(
                "POSTGRES_PASSWORD not set. Set either DATABASE_URL or POSTGRES_PASSWORD"
            )
        
        return (
            f"postgresql+psycopg2://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )
    
    class Config:
        """
        EN: Pydantic configuration - load from .env file
        VI: Cấu hình Pydantic - tải từ tệp .env
        """
        env_file = ".env"
        env_file_encoding = 'utf-8'
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """
    EN: Get cached settings instance
    VI: Lấy phiên bản cấu hình được lưu trong bộ nhớ cache
    
    Returns:
        Settings: Configuration object
    """
    return Settings()