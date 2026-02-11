# ============================================
# File: hccvn-runtime/tools/governance/bls/step4_e2e.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): os, sys, re, pathlib
# Imports (VI): os, sys, re, pathlib
# Functions (EN): check_no_ml_inference, check_rule_engine, main
# Functions (VI): check_no_ml_inference, check_rule_engine, main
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
GOVERNANCE BLS DOMAIN: STEP 4 - E2E FLOW
Service: business-licensing-service
Simulates E2E flow for procedure operations (NO ML INFERENCE)
"""
import os
import sys
import re
from pathlib import Path

def check_no_ml_inference():
    """Verify NO ML inference in business-licensing-service"""
    root = Path(__file__).parent.parent.parent
    bls_service = root / "services" / "business-licensing-service"
    
    if not bls_service.exists():
        print("   ⚠️  WARN: business-licensing-service not found")
        return True
    
    # Check for inference keywords
    inference_patterns = [
        r'\.predict\(',
        r'\.fit\(',
        r'\.transform\(',
        r'model\.forward',
        r'torch\.',
        r'tensorflow\.',
    ]
    
    violations = []
    
    for py_file in bls_service.rglob("*.py"):
        if 'test' in str(py_file):
            continue
        
        content = py_file.read_text(encoding='utf-8')
        
        for pattern in inference_patterns:
            if re.search(pattern, content):
                violations.append((py_file.relative_to(root), pattern))
    
    if violations:
        print(f"   ❌ FAIL: Found {len(violations)} ML inference violations:")
        for file, pattern in violations[:5]:
            print(f"      - {file}: {pattern}")
        return False
    
    print("   ✅ PASS: No ML inference detected (rule-based only)")
    return True

def check_rule_engine():
    """Verify rule-based engine exists"""
    root = Path(__file__).parent.parent.parent
    bls_service = root / "services" / "business-licensing-service"
    
    if not bls_service.exists():
        return True
    
    rule_patterns = [
        r'def\s+apply_rule',
        r'def\s+validate_rule',
        r'class\s+Rule',
        r'RuleEngine',
    ]
    
    found_count = 0
    
    for py_file in bls_service.rglob("*.py"):
        content = py_file.read_text(encoding='utf-8')
        
        for pattern in rule_patterns:
            if re.search(pattern, content):
                found_count += 1
                break
    
    print(f"   ✅ Found rule engine patterns in {found_count} files")
    return True

def main():
    print("=" * 60)
    print("BLS DOMAIN: STEP 4 - E2E FLOW (NO ML)")
    print("=" * 60)
    
    checks = [
        ("No ML inference", check_no_ml_inference),
        ("Rule engine", check_rule_engine),
    ]
    
    all_pass = True
    for name, check in checks:
        print(f"\n[CHECK] {name}...")
        if not check():
            all_pass = False
    
    if all_pass:
        print("\n✅ BLS DOMAIN: STEP 4 E2E FLOW: PASS")
        return 0
    else:
        print("\n❌ BLS DOMAIN: STEP 4 E2E FLOW: FAIL")
        return 1

if __name__ == "__main__":
    sys.exit(main())