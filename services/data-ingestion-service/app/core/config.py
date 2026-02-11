# ============================================
# File: hccvn-runtime/services/data-ingestion-service/app/core/config.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): os, typing, pydantic_settings
# Imports (VI): os, typing, pydantic_settings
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
File: app/core/config.py
Purpose: Centralized configuration management for data-ingestion-service
EN: Environment-driven settings for database, ingestion sources, and AI metadata
VI: Quản lý cấu hình dựa trên biến môi trường cho dịch vụ nhập dữ liệu
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    EN: Application settings loaded from environment variables
    VI: Cài đặt ứng dụng tải từ biến môi trường
    """

    # Application
    APP_NAME: str = "HCCVN-AI Data Ingestion Service"
    APP_VERSION: str = "1.0.0"
    ENV: str = os.getenv("ENV", "development")
    DEBUG: bool = ENV == "development"

    # Server
    PORT: int = int(os.getenv("INGESTION_PORT", 8082))
    HOST: str = os.getenv("INGESTION_HOST", "0.0.0.0")

    # Database (PostgreSQL only - NO sqlite)
    POSTGRES_HOST: str = os.getenv("POSTGRES_HOST", "localhost")
    POSTGRES_PORT: int = int(os.getenv("POSTGRES_PORT", 5432))
    POSTGRES_USER: str = os.getenv("POSTGRES_USER", "hccvn_user")
    POSTGRES_PASSWORD: str = os.getenv("POSTGRES_PASSWORD", "password")
    POSTGRES_DB: str = os.getenv("POSTGRES_DB", "hccvn_ai_db")
    
    # Database Connection Pool (100M/day optimization)
    DB_POOL_SIZE: int = int(os.getenv("DB_POOL_SIZE", 200))  # 10× increase for 5K peak RPS
    DB_MAX_OVERFLOW: int = int(os.getenv("DB_MAX_OVERFLOW", 300))  # Handle burst traffic
    DB_POOL_TIMEOUT: int = int(os.getenv("DB_POOL_TIMEOUT", 5))  # Fail fast on saturation
    DB_POOL_RECYCLE: int = int(os.getenv("DB_POOL_RECYCLE", 3600))  # Recycle connections hourly

    @property
    def DATABASE_URL(self) -> str:
        """PostgreSQL connection string"""
        return f"postgresql+psycopg2://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    # Ingestion Sources
    FOLDER_WATCH_ENABLED: bool = os.getenv("FOLDER_WATCH_ENABLED", "true").lower() == "true"
    FOLDER_WATCH_PATH: str = os.getenv("FOLDER_WATCH_PATH", "/mnt/input")
    FOLDER_WATCH_RECURSIVE: bool = os.getenv("FOLDER_WATCH_RECURSIVE", "true").lower() == "true"

    EMAIL_IMAP_ENABLED: bool = os.getenv("EMAIL_IMAP_ENABLED", "false").lower() == "true"
    EMAIL_IMAP_HOST: str = os.getenv("EMAIL_IMAP_HOST", "imap.gmail.com")
    EMAIL_IMAP_PORT: int = int(os.getenv("EMAIL_IMAP_PORT", 993))
    EMAIL_IMAP_USER: str = os.getenv("EMAIL_IMAP_USER", "")
    EMAIL_IMAP_PASSWORD: str = os.getenv("EMAIL_IMAP_PASSWORD", "")
    EMAIL_ATTACHMENT_EXTENSIONS: str = os.getenv("EMAIL_ATTACHMENT_EXTENSIONS", "pdf,docx,txt,xlsx,csv")

    REST_API_ENABLED: bool = os.getenv("REST_API_ENABLED", "true").lower() == "true"
    REST_API_MAX_FILE_SIZE: int = int(os.getenv("REST_API_MAX_FILE_SIZE", 104857600))  # 100 MB

    # Ingestion Behavior
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "/data/uploads")
    CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", 65536))  # 64 KB chunks (8× less CPU for checksum)
    MAX_CONCURRENT_UPLOADS: int = int(os.getenv("MAX_CONCURRENT_UPLOADS", 100))  # 10× throughput for 100M/day
    DEDUP_TIMEOUT_HOURS: int = int(os.getenv("DEDUP_TIMEOUT_HOURS", 168))  # 7 days to catch weekly duplicates

    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: str = os.getenv("LOG_FILE", "logs/ingestion_audit.log")

    # JWT (for validation only - DO NOT issue tokens here)
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    JWT_PUBLIC_KEY: Optional[str] = os.getenv("JWT_PUBLIC_KEY", None)

    class Config:
        """Pydantic configuration"""
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()