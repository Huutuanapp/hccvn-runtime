#!/usr/bin/env python
# ============================================
# File: hccvn-runtime/tools/test_validations.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): sys, app.core.config, pydantic
# Imports (VI): sys, app.core.config, pydantic
# Functions (EN): none
# Functions (VI): none
# Classes (EN): none
# Classes (VI): none
# Variables (EN): s1, s2, s6
# Variables (VI): s1, s2, s6
# ============================================
#!/usr/bin/env python
#!/usr/bin/env python
"""Test production safety validations"""

import sys
sys.path.insert(0, r"D:\HCCVN-AI\services\gateway-service")

from app.core.config import Settings
from pydantic import ValidationError

# Test 1: Development defaults should pass
print("Test 1: Development defaults")
s1 = Settings()
print(f"  ✓ ENV: {s1.ENV}")
print(f"  ✓ ALLOWED_ORIGINS: {s1.ALLOWED_ORIGINS}")

# Test 2: Production with valid ALLOWED_ORIGINS should pass
print("\nTest 2: Production with valid origins")
s2 = Settings(
    ENV="production",
    ALLOWED_ORIGINS="https://homefix.id.vn,https://api.homefix.id.vn"
)
print(f"  ✓ ENV: {s2.ENV}")
print(f"  ✓ ALLOWED_ORIGINS_list: {s2.allowed_origins_list}")

# Test 3: Production with EMPTY ALLOWED_ORIGINS should FAIL
print("\nTest 3: Production with empty origins (should fail)")
try:
    s3 = Settings(
        ENV="production",
        ALLOWED_ORIGINS=""
    )
    print("  ✗ FAILED - Should have raised ValidationError!")
    sys.exit(1)
except ValidationError as e:
    print(f"  ✓ Correctly rejected: {str(e).split(chr(10))[0]}")

# Test 4: Invalid ENV should fail
print("\nTest 4: Invalid ENV (should fail)")
try:
    s4 = Settings(ENV="staging")
    print("  ✗ FAILED - Should have raised ValidationError!")
    sys.exit(1)
except ValidationError as e:
    print(f"  ✓ Correctly rejected: {str(e).split(chr(10))[0]}")

# Test 5: Invalid PORT should fail
print("\nTest 5: Invalid PORT (should fail)")
try:
    s5 = Settings(PORT=99999)
    print("  ✗ FAILED - Should have raised ValidationError!")
    sys.exit(1)
except ValidationError as e:
    print(f"  ✓ Correctly rejected: {str(e).split(chr(10))[0]}")

# Test 6: Production with multiple valid origins
print("\nTest 6: Production with multiple origins")
s6 = Settings(
    ENV="production",
    ALLOWED_ORIGINS="https://homefix.id.vn,https://www.homefix.id.vn,https://app.homefix.id.vn,https://api.homefix.id.vn"
)
print(f"  ✓ Parsed {len(s6.allowed_origins_list)} origins")
print(f"  ✓ Origins: {s6.allowed_origins_list}")

print("\n✓✓✓ All validation tests passed!")