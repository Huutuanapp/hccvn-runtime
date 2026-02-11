# ============================================
# File: hccvn-runtime/services/gateway-service/app/core/config.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): functools, typing, urllib.parse, pydantic, pydantic_settings
# Imports (VI): functools, typing, urllib.parse, pydantic, pydantic_settings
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
Gateway Configuration (FINAL – SECURITY-FROZEN)

EN:
- Centralized, validated configuration for gateway-service.
- Gateway is the SINGLE trust boundary.
- Verify-only JWT (RS256 + JWKS).
- Fail-fast on misconfiguration.

VI:
- Cấu hình tập trung cho gateway-service.
- Gateway là ranh giới tin cậy DUY NHẤT.
- Chỉ xác thực JWT (RS256 + JWKS).
- Fail-fast nếu cấu hình sai.
"""

from functools import lru_cache
from typing import List
from urllib.parse import urlparse

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # ======================================================
    # APPLICATION
    # ======================================================
    APP_NAME: str = Field("gateway-service", description="Service name")
    APP_VERSION: str = Field("1.0.0", description="Service version")
    ENV: str = Field("development", description="Runtime environment")
    PORT: int = Field(8000, description="Gateway listen port")

    # ======================================================
    # OPERATIONAL
    # ======================================================
    LOG_LEVEL: str = Field("INFO", description="Logging level")
    REQUEST_TIMEOUT_SECONDS: int = Field(
        30, description="Default upstream request timeout (seconds)"
    )
    TRUST_PROXY_HEADERS: bool = Field(
        False, description="Honor proxy headers like X-Forwarded-For"
    )

    # ======================================================
    # RATE LIMIT (INFRA PROTECTION)
    # ======================================================
    RATE_LIMIT_REQUESTS: int = Field(
        60, description="Rate limit: requests per window"
    )
    RATE_LIMIT_WINDOW_SECONDS: int = Field(
        60, description="Rate limit window size (seconds)"
    )

    # ======================================================
    # AUTH / JWT (VERIFY ONLY – CONTRACT WITH AUTH-SERVICE)
    # ======================================================
    AUTH_JWKS_URL: str = Field(
        "http://auth-service:8001/.well-known/jwks.json",
        description="Auth-service JWKS endpoint",
    )

    # MUST match `JWT_ISSUER` in auth-service
    AUTH_ISSUER: str = Field(
        "hccvn-ai-auth",
        description="Expected JWT issuer (must match auth-service)",
    )

    # MUST match `JWT_AUDIENCE` in auth-service
    AUTH_AUDIENCE: str = Field(
        "hccvn-ai-clients",
        description="Expected JWT audience (must match auth-service)",
    )

    JWKS_CACHE_TTL: int = Field(
        300, description="JWKS cache TTL (seconds)"
    )

    JWKS_FETCH_TIMEOUT: int = Field(
        3, description="Timeout when fetching JWKS (seconds)"
    )

    # ======================================================
    # UPSTREAM SERVICES
    # ======================================================
    AUTH_BASE_URL: str = Field("http://auth-service:8001")
    USER_BASE_URL: str = Field("http://user-service:8081")
    BLS_BASE_URL: str = Field("http://bls-service:8090")
    AI_BASE_URL: str = Field("http://ai-service:8082")

    AGENT_ROUTER_BASE_URL: str = Field(
        "http://router-agent:8000",
        description="Agent Router base URL",
    )
    POLICY_SERVICE_BASE_URL: str = Field(
        "http://policy-service:8000",
        description="Policy-service base URL",
    )
    AUDIT_SERVICE_BASE_URL: str = Field(
        "http://audit-service:8000",
        description="Audit-service base URL",
    )

    # ======================================================
    # CORS
    # ======================================================
    ALLOWED_ORIGINS: str = Field(
        "", description="Comma-separated allowed CORS origins"
    )

    # ======================================================
    # COOKIE SECURITY
    # ======================================================
    SECURE_COOKIES: bool = Field(True, description="Use Secure cookies")
    SAMESITE_COOKIES: str = Field("Lax", description="SameSite cookie policy")

    # ======================================================
    # FEATURE FLAGS
    # ======================================================
    AGENT_SANDBOX_ENABLED: bool = Field(
        False, description="Enable Agent Sandbox proxy (READ-ONLY)"
    )

    # ======================================================
    # DERIVED
    # ======================================================
    @property
    def allowed_origins_list(self) -> List[str]:
        if not self.ALLOWED_ORIGINS.strip():
            return []
        return [
            o.strip()
            for o in self.ALLOWED_ORIGINS.split(",")
            if o.strip() and o.strip() != "*"
        ]

    # ======================================================
    # VALIDATORS (FAIL-FAST)
    # ======================================================
    @field_validator("ENV")
    @classmethod
    def validate_env(cls, v: str) -> str:
        allowed = {"development", "test", "staging", "production"}
        if v not in allowed:
            raise ValueError(f"ENV must be one of {allowed}, got '{v}'")
        return v

    @field_validator("PORT")
    @classmethod
    def validate_port(cls, v: int) -> int:
        if not (1 <= v <= 65535):
            raise ValueError(f"PORT must be between 1 and 65535, got {v}")
        return v

    @field_validator("SAMESITE_COOKIES")
    @classmethod
    def validate_samesite(cls, v: str) -> str:
        allowed = {"Lax", "Strict", "None"}
        if v not in allowed:
            raise ValueError(f"SAMESITE_COOKIES must be one of {allowed}, got '{v}'")
        return v

    @field_validator(
        "AUTH_BASE_URL",
        "USER_BASE_URL",
        "BLS_BASE_URL",
        "AI_BASE_URL",
        "AGENT_ROUTER_BASE_URL",
        "POLICY_SERVICE_BASE_URL",
        "AUDIT_SERVICE_BASE_URL",
        "AUTH_JWKS_URL",
    )
    @classmethod
    def validate_urls(cls, v: str) -> str:
        parsed = urlparse(v)
        if not parsed.scheme or not parsed.netloc:
            raise ValueError(f"Invalid URL: {v}")
        return v

    @field_validator("SECURE_COOKIES")
    @classmethod
    def validate_secure_cookies(cls, v: bool, info) -> bool:
        if info.data.get("ENV") == "production" and not v:
            raise ValueError(
                "SECURE_COOKIES must be enabled in production (HTTPS required)"
            )
        return v

    model_config = SettingsConfigDict(
        env_prefix="GATEWAY_",
        env_file=".env",
        case_sensitive=True,
        extra="ignore",
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """
    EN: Return cached Settings instance.
    VI: Trả về instance Settings đã cache.
    """
    return Settings()  # type: ignore[call-arg]