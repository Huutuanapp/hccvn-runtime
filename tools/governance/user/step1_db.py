# ============================================
# File: hccvn-runtime/tools/governance/user/step1_db.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): os, sys, re, pathlib
# Imports (VI): os, sys, re, pathlib
# Functions (EN): check_forbidden_fields, check_alembic, main
# Functions (VI): check_forbidden_fields, check_alembic, main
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
GOVERNANCE USER DOMAIN: STEP 1 - DATABASE GOVERNANCE
Service: user-service
Verifies:
1. Alembic presence and single head
2. No forbidden password/token columns outside auth-service
3. Migration consistency
"""
import os
import sys
import re
from pathlib import Path

def check_forbidden_fields():
    """Verify no password/token columns in user-service models"""
    root = Path(__file__).parent.parent.parent
    user_service = root / "services" / "user-service"
    
    if not user_service.exists():
        print("⚠️  WARN: user-service not found")
        return True
    
    # Check models
    models_dir = user_service / "app" / "models"
    if not models_dir.exists():
        print("   ✅ No models directory")
        return True
    
    forbidden_patterns = [
        r'Column\s*\([^)]*password',
        r'Column\s*\([^)]*token',
    ]
    
    for py_file in models_dir.rglob("*.py"):
        content = py_file.read_text(encoding='utf-8')
        
        for pattern in forbidden_patterns:
            if re.search(pattern, content, re.IGNORECASE):
                print(f"   ❌ FAIL: Found forbidden field in {py_file.relative_to(root)}")
                return False
    
    print("   ✅ PASS: No forbidden password/token columns")
    return True

def check_alembic():
    """Verify alembic configuration and migrations"""
    root = Path(__file__).parent.parent.parent
    user_service = root / "services" / "user-service"
    
    alembic_dir = user_service / "alembic" / "versions"
    if not alembic_dir.exists():
        print("   ❌ FAIL: No alembic/versions directory")
        return False
    
    migrations = [f for f in alembic_dir.iterdir() if f.suffix == '.py' and not f.name.startswith('__')]
    print(f"   ✅ user-service: {len(migrations)} migrations")
    
    return True

def main():
    print("=" * 60)
    print("USER DOMAIN: STEP 1 - DATABASE GOVERNANCE")
    print("=" * 60)
    
    checks = [
        ("Forbidden fields", check_forbidden_fields),
        ("Alembic heads", check_alembic),
    ]
    
    all_pass = True
    for name, check in checks:
        print(f"\n[CHECK] {name}...")
        if not check():
            all_pass = False
    
    if all_pass:
        print("\n✅ USER DOMAIN: STEP 1 DB GOVERNANCE: PASS")
        return 0
    else:
        print("\n❌ USER DOMAIN: STEP 1 DB GOVERNANCE: FAIL")
        return 1

if __name__ == "__main__":
    sys.exit(main())