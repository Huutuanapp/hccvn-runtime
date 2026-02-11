# ============================================
# File: hccvn-runtime/services/audit-service/app/core/config.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pydantic
# Imports (VI): pydantic
# Functions (EN): none
# Functions (VI): none
# Classes (EN): AuditServiceSettings
# Classes (VI): AuditServiceSettings
# Variables (EN): settings
# Variables (VI): settings
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/audit-service/app/core/config.py

EN:
Central configuration for audit-service.
This module defines all environment-based settings
used by runtime, database, and migration tools.

VI:
Cấu hình trung tâm cho audit-service.
File này định nghĩa toàn bộ biến môi trường
dùng cho runtime, database và migration (Alembic).
"""

from pydantic import BaseSettings, Field


class AuditServiceSettings(BaseSettings):
    """
    EN:
    Settings for Audit Service loaded from environment variables.

    VI:
    Cấu hình Audit Service được load từ biến môi trường.
    """

    # -------------------------------------------------
    # Service metadata
    # -------------------------------------------------
    SERVICE_NAME: str = Field(default="audit-service")
    SERVICE_PORT: int = Field(default=8000)

    # -------------------------------------------------
    # Database
    # -------------------------------------------------
    DATABASE_URL: str = Field(
        default="postgresql+psycopg2://audit:audit@localhost:5432/audit_db",
        description="PostgreSQL connection string"
    )

    # -------------------------------------------------
    # Retention policy (IMMUTABLE AUDIT)
    # -------------------------------------------------
    AUDIT_RETENTION_DAYS: int = Field(
        default=365,
        description="Number of days to retain audit records"
    )

    ENABLE_RETENTION_CLEANUP: bool = Field(
        default=False,
        description="Enable scheduled retention cleanup job"
    )

    class Config:
        """
        EN: Pydantic settings configuration.
        VI: Cấu hình cho Pydantic Settings.
        """
        env_file = ".env"
        env_file_encoding = "utf-8"


# Singleton settings instance
settings = AuditServiceSettings()