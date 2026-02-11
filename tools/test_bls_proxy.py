# ============================================
# File: hccvn-runtime/tools/test_bls_proxy.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): requests, json
# Imports (VI): requests, json
# Functions (EN): none
# Functions (VI): none
# Classes (EN): none
# Classes (VI): none
# Variables (EN): BASE_URL
# Variables (VI): BASE_URL
# ============================================
"""
Test script để verify BLS proxy routing
Test tại http://localhost:8000/api/bls/*
"""

import requests
import json

BASE_URL = "http://localhost:8000"

print("=" * 60)
print("TEST 1: Health check gateway")
print("=" * 60)
try:
    response = requests.get(f"{BASE_URL}/health", timeout=5)
    print(f"✅ Gateway health: {response.status_code}")
    print(f"   Response: {response.json()}")
except Exception as e:
    print(f"❌ Gateway health failed: {e}")

print("\n" + "=" * 60)
print("TEST 2: GET /api/bls/cases (without auth)")
print("=" * 60)
try:
    response = requests.get(
        f"{BASE_URL}/api/bls/cases",
        timeout=10,
    )
    print(f"📡 Status: {response.status_code}")
    print(f"   Headers: {dict(response.headers)}")
    print(f"   Body preview: {response.text[:200]}")
except Exception as e:
    print(f"❌ Request failed: {e}")

print("\n" + "=" * 60)
print("TEST 3: GET /api/bls/cases/stats (without auth)")
print("=" * 60)
try:
    response = requests.get(
        f"{BASE_URL}/api/bls/cases/stats",
        timeout=10,
    )
    print(f"📡 Status: {response.status_code}")
    print(f"   Headers: {dict(response.headers)}")
    print(f"   Body: {response.text[:300]}")
except Exception as e:
    print(f"❌ Request failed: {e}")

print("\n" + "=" * 60)
print("TEST 4: GET /api/bls/cases với mock headers")
print("=" * 60)
try:
    response = requests.get(
        f"{BASE_URL}/api/bls/cases",
        headers={
            "Authorization": "Bearer test_token",
            "X-Role": "OFFICER",
            "X-User-Id": "test-user-123",
        },
        timeout=10,
    )
    print(f"📡 Status: {response.status_code}")
    print(f"   Headers preserved in request")
    print(f"   Body preview: {response.text[:200]}")
except Exception as e:
    print(f"❌ Request failed: {e}")

print("\n" + "=" * 60)
print("✅ PROXY TEST COMPLETE")
print("=" * 60)
print("\nKẾT LUẬN:")
print("- Nếu status = 401/403: Proxy hoạt động ✅ (cần auth)")
print("- Nếu status = 502: BLS service không kết nối được")
print("- Nếu status = 504: Timeout (> 30s)")
print("- Nếu status = 200: Proxy + BLS đều hoạt động hoàn hảo! 🎉")