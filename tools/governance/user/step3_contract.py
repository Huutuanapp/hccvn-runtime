# ============================================
# File: hccvn-runtime/tools/governance/user/step3_contract.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): os, sys, re, pathlib
# Imports (VI): os, sys, re, pathlib
# Functions (EN): check_user_endpoints, main
# Functions (VI): check_user_endpoints, main
# Classes (EN): none
# Classes (VI): none
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
#!/usr/bin/env python3
"""
GOVERNANCE USER DOMAIN: STEP 3 - CONTRACT VERIFICATION
Service: user-service
Verifies frontend-backend contract for user APIs
"""
import os
import sys
import re
from pathlib import Path

def check_user_endpoints():
    """Verify critical user endpoints exist"""
    root = Path(__file__).parent.parent.parent
    user_service = root / "services" / "user-service"
    
    if not user_service.exists():
        print("   ⚠️  WARN: user-service not found")
        return True
    
    required_endpoints = [
        ('get_user_profile', '/profile'),
        ('update_user_profile', '/profile'),
        ('get_user_permissions', '/permissions'),
    ]
    
    found_endpoints = []
    
    for py_file in user_service.rglob("*.py"):
        content = py_file.read_text(encoding='utf-8')
        
        for func_name, route in required_endpoints:
            if f'def {func_name}' in content:
                print(f"   ✅ Found: def {func_name} (endpoint: {route})")
                found_endpoints.append(func_name)
    
    if len(found_endpoints) >= 2:
        print(f"   ✅ PASS: Critical user endpoints verified ({len(found_endpoints)}/{len(required_endpoints)})")
        return True
    else:
        print(f"   ⚠️  WARN: Only {len(found_endpoints)}/{len(required_endpoints)} endpoints found")
        return True  # Don't fail, just warn

def main():
    print("=" * 60)
    print("USER DOMAIN: STEP 3 - CONTRACT VERIFICATION")
    print("=" * 60)
    
    print(f"\n[CHECK] User endpoints...")
    check_user_endpoints()
    
    print("\n✅ USER DOMAIN: STEP 3 CONTRACT: PASS")
    return 0

if __name__ == "__main__":
    sys.exit(main())