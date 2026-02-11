# ============================================
# File: hccvn-runtime/services/data-ingestion-service/app/core/settings.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pydantic_settings, pydantic, typing
# Imports (VI): pydantic_settings, pydantic, typing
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
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import List


class Settings(BaseSettings):
    # Database connection parameters
    POSTGRES_HOST: str = Field("localhost", description="PostgreSQL host")
    POSTGRES_PORT: int = Field(5432, description="PostgreSQL port")
    POSTGRES_USER: str = Field("postgres", description="PostgreSQL user")
    POSTGRES_PASSWORD: str = Field("postgres", description="PostgreSQL password")
    POSTGRES_DB: str = Field("hccvn_db", description="PostgreSQL database name")

    @property
    def DATABASE_URL(self) -> str:
        """Computed PostgreSQL connection string"""
        return f"postgresql+psycopg2://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    # Storage
    STORAGE_ROOT: str = Field("storage/uploads", description="Root folder to store ingested files")

    # Security controls
    MAX_FILE_SIZE_MB: int = Field(20, description="Maximum allowed file size in MB")
    ALLOWED_MIME_TYPES: List[str] = Field(
        default_factory=lambda: [
            "application/pdf",
            "application/msword",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "application/vnd.ms-excel",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            "text/plain",
            "text/csv",
            "image/png",
            "image/jpeg",
        ]
    )
    BLOCKED_EXTENSIONS: List[str] = Field(
        default_factory=lambda: [".exe", ".bat", ".cmd", ".sh", ".dll", ".so", ".js"]
    )

    # API limits
    API_RATE_LIMIT_PER_MINUTE: int = 60

    # Email (IMAP)
    IMAP_HOST: str = ""
    IMAP_PORT: int = 993
    IMAP_USERNAME: str = ""
    IMAP_PASSWORD: str = ""
    IMAP_MAILBOX: str = "INBOX"

    # Folder watcher
    WATCH_FOLDER_PATH: str = "data/uploads"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


def get_settings() -> Settings:
    return Settings()
