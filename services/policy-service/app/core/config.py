# ============================================
# File: hccvn-runtime/services/policy-service/app/core/config.py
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
# File Path: services/policy-service/app/core/config.py
"""
Policy Service Configuration
EN/VI: Cấu hình tập trung cho policy-service (evaluate-only).
"""
from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    APP_NAME: str = Field("policy-service")
    APP_VERSION: str = Field("0.1.0")
    ENV: str = Field("development")
    PORT: int = Field(8000)

    # Policies
    POLICY_PATH: str = Field("policies/default.yaml", description="Policy file path")
    POLICY_CACHE_TTL_SECONDS: int = Field(5, description="Hot-reload TTL (seconds)")

    model_config = SettingsConfigDict(
        env_prefix="POLICY_",
        env_file=".env",
        case_sensitive=True,
        extra="ignore",
    )

@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()  # type: ignore