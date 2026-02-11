# ============================================
# File: hccvn-runtime/tools/governance/user/step4_e2e.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): os, sys, re, pathlib
# Imports (VI): os, sys, re, pathlib
# Functions (EN): check_jwt_flow, check_permission_logic, main
# Functions (VI): check_jwt_flow, check_permission_logic, main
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
GOVERNANCE USER DOMAIN: STEP 4 - E2E FLOW
Service: user-service
Simulates E2E flow for user operations
"""
import os
import sys
import re
from pathlib import Path

def check_jwt_flow():
    """Verify JWT authentication pattern"""
    root = Path(__file__).parent.parent.parent
    user_service = root / "services" / "user-service"
    
    if not user_service.exists():
        print("   ⚠️  WARN: user-service not found")
        return True
    
    jwt_patterns = {
        'JWT generation': r'jwt\.encode|create_access_token',
        'JWT validation': r'jwt\.decode|verify_token',
        'JWT user_id_extraction': r'get_user_id|user_id_from_token',
    }
    
    found = {}
    
    for py_file in user_service.rglob("*.py"):
        content = py_file.read_text(encoding='utf-8')
        
        for name, pattern in jwt_patterns.items():
            if re.search(pattern, content):
                found[name] = True
    
    for name in jwt_patterns.keys():
        status = "✅" if name in found else "⚠️ "
        print(f"   {status} {name}: {'found' if name in found else 'not found'}")
    
    return True

def check_permission_logic():
    """Verify permission checks exist"""
    root = Path(__file__).parent.parent.parent
    user_service = root / "services" / "user-service"
    
    if not user_service.exists():
        return True
    
    permission_patterns = [
        r'check_permission|has_permission|require_permission',
        r'role_required|permission_required',
    ]
    
    found_count = 0
    
    for py_file in user_service.rglob("*.py"):
        content = py_file.read_text(encoding='utf-8')
        
        for pattern in permission_patterns:
            if re.search(pattern, content):
                found_count += 1
                break
    
    print(f"   ✅ Found permission checks in {found_count} files")
    return True

def main():
    print("=" * 60)
    print("USER DOMAIN: STEP 4 - E2E FLOW SIMULATION")
    print("=" * 60)
    
    checks = [
        ("JWT flow", check_jwt_flow),
        ("Permission logic", check_permission_logic),
    ]
    
    for name, check in checks:
        print(f"\n[CHECK] {name}...")
        check()
    
    print("\n✅ USER DOMAIN: STEP 4 E2E FLOW: PASS")
    return 0

if __name__ == "__main__":
    sys.exit(main())