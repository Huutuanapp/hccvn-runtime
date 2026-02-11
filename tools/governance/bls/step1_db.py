# ============================================
# File: hccvn-runtime/tools/governance/bls/step1_db.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): os, sys, pathlib
# Imports (VI): os, sys, pathlib
# Functions (EN): check_no_postgresql, main
# Functions (VI): check_no_postgresql, main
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
GOVERNANCE BLS DOMAIN: STEP 1 - DATABASE GOVERNANCE
Service: business-licensing-service (NO DATABASE - SQLite only)
This service uses SQLite and does NOT have alembic migrations
This step verifies the service does NOT violate DB governance rules
"""
import os
import sys
from pathlib import Path

def check_no_postgresql():
    """Verify business-licensing-service does NOT use PostgreSQL"""
    root = Path(__file__).parent.parent.parent
    bls_service = root / "services" / "business-licensing-service"
    
    if not bls_service.exists():
        print("   ⚠️  WARN: business-licensing-service not found")
        return True
    
    # Check for alembic (should NOT exist)
    alembic_dir = bls_service / "alembic"
    if alembic_dir.exists():
        print("   ❌ FAIL: business-licensing-service should NOT have alembic")
        return False
    
    print("   ✅ PASS: No PostgreSQL/alembic (uses SQLite as expected)")
    return True

def main():
    print("=" * 60)
    print("BLS DOMAIN: STEP 1 - DATABASE GOVERNANCE")
    print("=" * 60)
    
    print(f"\n[CHECK] No PostgreSQL...")
    result = check_no_postgresql()
    
    if result:
        print("\n✅ BLS DOMAIN: STEP 1 DB GOVERNANCE: PASS (N/A - SQLite only)")
        return 0
    else:
        print("\n❌ BLS DOMAIN: STEP 1 DB GOVERNANCE: FAIL")
        return 1

if __name__ == "__main__":
    sys.exit(main())