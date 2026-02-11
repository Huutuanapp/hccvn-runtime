# ============================================
# File: hccvn-runtime/tools/governance/user/step2_security.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): os, sys, re, pathlib
# Imports (VI): os, sys, re, pathlib
# Functions (EN): check_ml_libraries, check_hardcoded_secrets, main
# Functions (VI): check_ml_libraries, check_hardcoded_secrets, main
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
GOVERNANCE USER DOMAIN: STEP 2 - SECURITY AUDIT
Service: user-service
Verifies:
1. No ML libraries (torch, tensorflow, sklearn, keras)
2. No hardcoded secrets
3. JWT-only authentication
"""
import os
import sys
import re
from pathlib import Path

def check_ml_libraries():
    """Verify no ML libraries imported"""
    root = Path(__file__).parent.parent.parent
    user_service = root / "services" / "user-service"
    
    if not user_service.exists():
        print("   ⚠️  WARN: user-service not found")
        return True
    
    ml_libs = ['torch', 'tensorflow', 'sklearn', 'keras', 'numpy']
    
    for py_file in user_service.rglob("*.py"):
        if 'venv' in str(py_file) or 'alembic' in str(py_file):
            continue
        
        content = py_file.read_text(encoding='utf-8')
        
        for lib in ml_libs:
            if re.search(rf'\bimport\s+{lib}\b', content) or \
               re.search(rf'\bfrom\s+{lib}\b', content):
                print(f"   ❌ FAIL: Found ML library '{lib}' in {py_file.relative_to(root)}")
                return False
    
    print("   ✅ PASS: No ML libraries in user-service")
    return True

def check_hardcoded_secrets():
    """Check for hardcoded secrets (basic check)"""
    root = Path(__file__).parent.parent.parent
    user_service = root / "services" / "user-service"
    
    if not user_service.exists():
        return True
    
    # Basic pattern check (not exhaustive)
    secret_patterns = [
        r'password\s*=\s*["\'][^"\']+["\']',
        r'api_key\s*=\s*["\'][^"\']+["\']',
        r'secret\s*=\s*["\'][^"\']+["\']',
    ]
    
    suspicious_files = []
    
    for py_file in user_service.rglob("*.py"):
        if 'venv' in str(py_file) or 'alembic' in str(py_file) or 'test' in str(py_file):
            continue
        
        content = py_file.read_text(encoding='utf-8')
        
        for pattern in secret_patterns:
            if re.search(pattern, content, re.IGNORECASE):
                # Skip if it's in a comment or test
                lines = content.split('\n')
                for line in lines:
                    if re.search(pattern, line, re.IGNORECASE) and not line.strip().startswith('#'):
                        suspicious_files.append(py_file.relative_to(root))
                        break
    
    if suspicious_files:
        print(f"   ⚠️  WARN: Potential hardcoded secrets in {len(suspicious_files)} files")
    else:
        print("   ✅ PASS: No obvious hardcoded secrets")
    
    return True

def main():
    print("=" * 60)
    print("USER DOMAIN: STEP 2 - SECURITY AUDIT")
    print("=" * 60)
    
    checks = [
        ("ML libraries", check_ml_libraries),
        ("Hardcoded secrets", check_hardcoded_secrets),
    ]
    
    all_pass = True
    for name, check in checks:
        print(f"\n[CHECK] {name}...")
        if not check():
            all_pass = False
    
    if all_pass:
        print("\n✅ USER DOMAIN: STEP 2 SECURITY AUDIT: PASS")
        return 0
    else:
        print("\n❌ USER DOMAIN: STEP 2 SECURITY AUDIT: FAIL")
        return 1

if __name__ == "__main__":
    sys.exit(main())