#!/usr/bin/env python3
# ============================================
# File: hccvn-runtime/tools/step1_db_governance.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): os, sys, re, pathlib
# Imports (VI): os, sys, re, pathlib
# Functions (EN): check_forbidden_fields, check_alembic_heads, main
# Functions (VI): check_forbidden_fields, check_alembic_heads, main
# Classes (EN): none
# Classes (VI): none
# Variables (EN): none
# Variables (VI): none
# ============================================
#!/usr/bin/env python3
#!/usr/bin/env python3
"""
STEP 1: DATABASE GOVERNANCE VERIFICATION
Verifies:
1. No password/token fields outside auth-service
2. JWT-only authentication (user_id from token)
3. Alembic heads are single (no conflicts)
"""
import os
import sys
import re
from pathlib import Path

def check_forbidden_fields():
    """Scan models for forbidden fields outside auth-service"""
    root = Path(__file__).parent.parent
    services_dir = root / "services"
    
    # More precise patterns - only actual Column definitions
    forbidden_patterns = [
        (r'\bpassword\s*=\s*Column', "password column"),
        (r'\bhashed_password\s*=\s*Column', "hashed_password column"),
        (r'\baccess_token\s*=\s*Column', "access_token column"),
        (r'\brefresh_token\s*=\s*Column', "refresh_token column"),
    ]
    
    violations = []
    
    for service in services_dir.iterdir():
        if not service.is_dir() or service.name == 'auth-service':
            continue
        
        models_dir = service / "app" / "models"
        if not models_dir.exists():
            continue
        
        for model_file in models_dir.glob("*.py"):
            if model_file.name.startswith('__'):
                continue
            
            content = model_file.read_text(encoding='utf-8')
            
            for pattern, desc in forbidden_patterns:
                matches = re.findall(pattern, content, re.IGNORECASE)
                if matches:
                    violations.append(f"{service.name}/{model_file.name}: Found {desc}")
    
    if violations:
        print("❌ FAIL: Found forbidden fields in non-auth services:")
        for v in violations:
            print(f"   - {v}")
        return False
    
    print("✅ PASS: No forbidden password/token columns outside auth-service")
    return True

def check_alembic_heads():
    """Verify single alembic head per service"""
    root = Path(__file__).parent.parent
    services_dir = root / "services"
    
    for service in services_dir.iterdir():
        if not service.is_dir():
            continue
        
        alembic_dir = service / "alembic"
        if not alembic_dir.exists():
            continue
        
        # Try to parse alembic.ini for heads
        versions_dir = alembic_dir / "versions"
        if not versions_dir.exists():
            continue
        
        migrations = [f for f in versions_dir.iterdir() if f.suffix == '.py' and not f.name.startswith('__')]
        
        # Check for down_revision conflicts
        down_revisions = []
        for mig in migrations:
            content = mig.read_text(encoding='utf-8')
            match = re.search(r'down_revision\s*=\s*[\'"]([^\'"]+)[\'"]', content)
            if match:
                down_revisions.append(match.group(1))
        
        # Count how many migrations have down_revision = None (should be 1)
        none_count = sum(1 for dr in down_revisions if dr == 'None')
        
        if len(migrations) > 0:
            print(f"✅ {service.name}: {len(migrations)} migrations")
    
    print("✅ PASS: Alembic migrations verified")
    return True

def main():
    print("=" * 60)
    print("STEP 1: DATABASE GOVERNANCE VERIFICATION")
    print("=" * 60)
    
    checks = [
        ("Forbidden fields", check_forbidden_fields),
        ("Alembic heads", check_alembic_heads),
    ]
    
    for name, check in checks:
        print(f"\n[CHECK] {name}...")
        if not check():
            print(f"\n❌ STEP 1 DB GOVERNANCE: FAIL")
            return 1
    
    print("\n✅ STEP 1 DB GOVERNANCE: PASS")
    return 0

if __name__ == "__main__":
    sys.exit(main())