# ============================================
# File: hccvn-runtime/services/auth-service/app/core/config.py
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
# File: services/auth-service/app/core/config.py
"""
Auth Service Configuration (SECURITY-FROZEN)

EN:
- Central configuration for Auth-Service (JWT ISSUER ONLY).
- Auth-service issues tokens, NEVER verifies runtime JWT.
- Designed for Gateway + Policy + Audit + Explainability architecture.

VI:
- Cấu hình trung tâm cho Auth-Service (CHỈ PHÁT HÀNH TOKEN).
- Auth-service KHÔNG xác thực JWT runtime.
- Thiết kế cho kiến trúc Gateway + Policy + Audit + Giải trình.

SECURITY LOCK:
- Auth-service = ISSUER ONLY
- Gateway = TRUST BOUNDARY
"""

from pydantic_settings import BaseSettings
from typing import List, Optional
from functools import lru_cache
import os


class Settings(BaseSettings):
    # ======================================================
    # APPLICATION
    # ======================================================
    APP_NAME: str = "HCCVN-AI Auth Service"
    APP_VERSION: str = "1.0.0"
    ENV: str = "development"  # development | staging | production
    PORT: int = 8080
    DEBUG: bool = False

    # ======================================================
    # DATABASE (POSTGRESQL ONLY – SECURITY FROZEN)
    # ======================================================
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "hccvn_auth"
    POSTGRES_USER: str = "hccvn_user"
    POSTGRES_PASSWORD: str = ""

    # ======================================================
    # MONGODB (CACHE / TRACE)
    # ======================================================
    MONGO_URI: str = "mongodb://mongoadmin:mongodb@mongodb:27017/hccvn_ai?authSource=admin"
    MONGO_DB: str = "hccvn_ai"

    @property
    def DATABASE_URL(self) -> str:
        """
        EN: PostgreSQL SQLAlchemy URL (psycopg2 only).
        VI: URL PostgreSQL cho SQLAlchemy (chỉ psycopg2).
        """
        if not self.POSTGRES_HOST or not self.POSTGRES_DB or not self.POSTGRES_USER:
            raise ValueError("Missing required POSTGRES_* variables")

        if self.POSTGRES_PASSWORD:
            return (
                f"postgresql+psycopg2://{self.POSTGRES_USER}:"
                f"{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:"
                f"{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
            )

        return (
            f"postgresql+psycopg2://{self.POSTGRES_USER}@"
            f"{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    # ======================================================
    # JWT – OFFICIAL (RS256 + JWKS)
    # ======================================================
    JWT_ISSUER: str = "hccvn-ai-auth"
    JWT_AUDIENCE: str = "hccvn-ai-clients"
    JWT_ALGORITHM: str = "RS256"

    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Directory chứa RSA key active (private + public)
    JWT_KEY_DIR: str = "app/core/keys/active"

    # ======================================================
    # JWT – LEGACY (HS256 – DISABLED BY DEFAULT)
    # ======================================================
    JWT_SECRET_KEY: Optional[str] = None
    """
    ⚠️ LEGACY – DO NOT USE FOR RUNTIME AUTHORIZATION

    EN:
    - Only for legacy activation / reset tokens if explicitly enabled.
    - MUST NOT be used for access tokens in production.

    VI:
    - Chỉ dùng cho token kích hoạt / reset cũ nếu bật thủ công.
    - KHÔNG dùng cho access token runtime.
    """

    ALLOW_LEGACY_HS256: bool = False

    # ======================================================
    # EMAIL / ACTIVATION (NON-DECISIONAL)
    # ======================================================
    ACTIVATION_TOKEN_EXPIRE_HOURS: int = 24

    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM_EMAIL: str = ""
    SMTP_FROM_NAME: str = "HCCVN-AI System"
    SMTP_TLS: bool = True

    # ======================================================
    # FRONTEND
    # ======================================================
    FRONTEND_URL: str = "http://localhost:3000"

    # ======================================================
    # CORS
    # ======================================================
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:5173"

    @property
    def allowed_origins_list(self) -> List[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",") if o.strip()]

    # ======================================================
    # PASSWORD / SECURITY
    # ======================================================
    BCRYPT_ROUNDS: int = 12
    PASSWORD_MIN_LENGTH: int = 8
    PASSWORD_REQUIRE_UPPERCASE: bool = True
    PASSWORD_REQUIRE_LOWERCASE: bool = True
    PASSWORD_REQUIRE_DIGIT: bool = True
    PASSWORD_REQUIRE_SPECIAL: bool = True

    # ======================================================
    # RATE LIMIT (LOGIN ONLY)
    # ======================================================
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_REQUESTS: int = 5
    RATE_LIMIT_WINDOW_SECONDS: int = 300

    # ======================================================
    # SECURITY FROZEN MODE (HARD LOCK)
    # ======================================================
    AUTH_SERVICE_MODE: str = "SECURITY_FROZEN"

    ALLOW_SCHEMA_CHANGES: bool = False
    ALLOW_PROFILE_FIELDS: bool = False
    ALLOW_AI_LOGIC: bool = False

    # ======================================================
    # ADMIN BOOTSTRAP (OPTIONAL)
    # ======================================================
    ADMIN_EMAIL: Optional[str] = None
    ADMIN_PASSWORD: Optional[str] = None

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
        extra = "allow"


@lru_cache()
def get_settings() -> Settings:
    """
    Singleton settings loader.
    """
    return Settings()
