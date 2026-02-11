# ============================================
# File: hccvn-runtime/services/gateway-service/app/core/security/jwks_client.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): time, threading, requests, typing, app.core.config
# Imports (VI): time, threading, requests, typing, app.core.config
# Functions (EN): none
# Functions (VI): none
# Classes (EN): JWKSFetchError, JWKSCache
# Classes (VI): JWKSFetchError, JWKSCache
# Variables (EN): jwks_cache
# Variables (VI): jwks_cache
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
JWKS Client (Gateway – SECURITY-FROZEN)

EN:
- Fetch JWKS from auth-service.
- Cache keys with TTL.
- Provide kid → public key lookup.

VI:
- Lấy JWKS từ auth-service.
- Cache theo TTL.
- Tra public key theo kid.
"""

import time
import threading
import requests
from typing import Dict, Any

from app.core.config import get_settings


class JWKSFetchError(Exception):
    pass


class JWKSCache:
    """
    Thread-safe JWKS cache with TTL.
    """

    def __init__(self):
        self._lock = threading.Lock()
        self._keys: Dict[str, dict] = {}
        self._expires_at: float = 0.0

    def get(self) -> Dict[str, dict]:
        """
        Return cached JWKS, refresh if expired.
        """
        now = time.time()
        if now < self._expires_at and self._keys:
            return self._keys

        with self._lock:
            # Double-check after acquiring lock
            now = time.time()
            if now < self._expires_at and self._keys:
                return self._keys

            self._refresh()
            return self._keys

    def _refresh(self) -> None:
        """
        Fetch JWKS from auth-service and update cache.
        """
        settings = get_settings()
        last_err = None
        for attempt in range(2):
            try:
                resp = requests.get(
                    settings.AUTH_JWKS_URL,
                    timeout=settings.JWKS_FETCH_TIMEOUT,
                )
                resp.raise_for_status()
                data = resp.json()

                if "keys" not in data or not isinstance(data["keys"], list):
                    raise JWKSFetchError("Invalid JWKS payload")

                keys: Dict[str, dict] = {}
                for key in data["keys"]:
                    kid = key.get("kid")
                    if not kid:
                        continue
                    keys[kid] = key

                if not keys:
                    raise JWKSFetchError("No valid keys in JWKS")

                self._keys = keys
                self._expires_at = time.time() + settings.JWKS_CACHE_TTL
                return

            except Exception as exc:
                last_err = exc
                if attempt == 0:
                    continue

        # Fail-safe: keep old keys if exist
        if not self._keys:
            raise last_err
        # Log & continue with stale keys (prefer availability over freshness)
        return


jwks_cache = JWKSCache()
