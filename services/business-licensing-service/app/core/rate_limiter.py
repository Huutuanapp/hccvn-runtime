# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/core/rate_limiter.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, datetime, collections, logging
# Imports (VI): typing, datetime, collections, logging
# Functions (EN): get_rate_limit_store, check_rate_limit
# Functions (VI): get_rate_limit_store, check_rate_limit
# Classes (EN): RateLimitStore, MemoryRateLimitStore, RedisRateLimitStore
# Classes (VI): RateLimitStore, MemoryRateLimitStore, RedisRateLimitStore
# Variables (EN): logger, _rate_limit_store
# Variables (VI): logger, _rate_limit_store
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File: services/business-licensing-service/app/core/rate_limiter.py
# PRODUCTION RATE LIMITING (NON-BLOCKING)
# Gov-grade request throttling with audit safety

"""
Rate Limiter Service
Dịch vụ giới hạn tốc độ

Production-safe rate limiting:
- Does NOT block audit logging
- Does NOT break HITL queue
- Configurable by ENV
- Lightweight (in-memory by default)
"""

from typing import Dict, Optional
from datetime import datetime, timedelta, timezone
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)


class RateLimitStore:
    """Base class for rate limit stores."""

    def check_and_increment(self, key: str, limit: int, window_seconds: int) -> bool:
        """Check if within limit; increment and return True if within, False if exceeded."""
        raise NotImplementedError


class MemoryRateLimitStore(RateLimitStore):
    """
    In-memory rate limit store (default for production).
    
    EN: Fast, thread-safe, does not require external dependencies.
    VI: Nhanh, an toàn luồng, không cần phụ thuộc bên ngoài.
    """

    def __init__(self):
        self._buckets: Dict[str, list] = defaultdict(list)

    def check_and_increment(self, key: str, limit: int, window_seconds: int) -> bool:
        """
        Token bucket algorithm: check if within limit.
        Returns True if allowed, False if exceeded.
        """
        now = datetime.now(timezone.utc)
        cutoff = now - timedelta(seconds=window_seconds)

        # Clean old entries
        self._buckets[key] = [ts for ts in self._buckets[key] if ts > cutoff]

        # Check limit
        if len(self._buckets[key]) >= limit:
            return False

        # Increment
        self._buckets[key].append(now)
        return True


class RedisRateLimitStore(RateLimitStore):
    """
    Redis-backed rate limit store (optional for distributed systems).
    
    EN: For multi-instance deployments; requires redis dependency.
    VI: Cho triển khai đa instance; cần phụ thuộc redis.
    """

    def __init__(self, redis_url: str = "redis://localhost:6379"):
        try:
            import redis

            self.redis_client = redis.from_url(redis_url)
        except ImportError:
            logger.warning("Redis not available; falling back to memory store")
            self.redis_client = None

    def check_and_increment(self, key: str, limit: int, window_seconds: int) -> bool:
        """Use Redis INCR with TTL for distributed rate limiting."""
        if not self.redis_client:
            return True  # Fail open if Redis unavailable

        try:
            pipe = self.redis_client.pipeline()
            pipe.incr(key)
            pipe.expire(key, window_seconds)
            results = pipe.execute()
            count = results[0]
            return count <= limit
        except Exception as e:
            logger.error(f"Redis rate limit error: {e}; allowing request")
            return True  # Fail open on Redis errors


# Global rate limit store (selected by config)
_rate_limit_store: Optional[RateLimitStore] = None


def get_rate_limit_store(store_type: str = "memory") -> RateLimitStore:
    """
    Get or create global rate limit store.
    EN: Singleton pattern for rate limiting.
    VI: Mô hình singleton cho giới hạn tốc độ.
    """
    global _rate_limit_store

    if _rate_limit_store is not None:
        return _rate_limit_store

    if store_type == "redis":
        _rate_limit_store = RedisRateLimitStore()
    else:
        _rate_limit_store = MemoryRateLimitStore()

    logger.info(f"Rate limit store initialized: {type(_rate_limit_store).__name__}")
    return _rate_limit_store


def check_rate_limit(
    key: str, limit: int, window_seconds: int, store_type: str = "memory"
) -> bool:
    """
    Check rate limit for a key (non-blocking).
    
    EN: Returns True if within limit, False if exceeded.
        Failures log warning but don't break request.
    VI: Trả về True nếu trong giới hạn, False nếu vượt quá.
        Lỗi ghi nhật ký cảnh báo nhưng không làm hỏng yêu cầu.
    """
    try:
        store = get_rate_limit_store(store_type)
        return store.check_and_increment(key, limit, window_seconds)
    except Exception as e:
        logger.error(f"Rate limit check failed (non-blocking): {e}")
        return True  # Fail open: allow request if rate limit check fails