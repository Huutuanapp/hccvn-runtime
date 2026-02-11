# ============================================
# File: hccvn-runtime/services/auth-service/app/core/mongo.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, motor.motor_asyncio, app.core.config
# Imports (VI): typing, motor.motor_asyncio, app.core.config
# Functions (EN): get_mongo_client, get_mongo_db
# Functions (VI): get_mongo_client, get_mongo_db
# Classes (EN): none
# Classes (VI): none
# Variables (EN): _settings, _client
# Variables (VI): _settings, _client
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
File: services/auth-service/app/core/mongo.py
Purpose:
- Async Mongo client for cache/metadata/explainability traces.
- Dependency helpers for FastAPI routers.

EN:
- Provides a singleton Motor client bound to MONGO_URI.
- Use get_mongo_db() in routers for async access.

VI:
- Cung cấp client Motor singleton kết nối MONGO_URI.
- Dùng get_mongo_db() trong router để truy cập async.
"""

from typing import AsyncGenerator
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from app.core.config import get_settings

_settings = get_settings()
_client: AsyncIOMotorClient | None = None


def get_mongo_client() -> AsyncIOMotorClient:
    """
    EN: Lazily create/reuse a single Motor client.
    VI: Khởi tạo/tái sử dụng Motor client duy nhất.
    """
    global _client
    if _client is None:
        _client = AsyncIOMotorClient(_settings.MONGO_URI)
    return _client


def get_mongo_db() -> AsyncGenerator[AsyncIOMotorDatabase, None]:
    """
    EN: FastAPI dependency yielding the configured Mongo database.
    VI: Dependency FastAPI trả về database Mongo đã cấu hình.
    """
    client = get_mongo_client()
    db = client[_settings.MONGO_DB]
    try:
        yield db
    finally:
        # EN: Do not close client here; shared across app lifetime.
        # VI: Không đóng client tại đây; dùng chung cho cả ứng dụng.
        pass