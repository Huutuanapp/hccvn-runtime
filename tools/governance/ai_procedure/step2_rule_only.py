# ============================================
# File: hccvn-runtime/tools/governance/ai_procedure/step2_rule_only.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): os, sys, re, pathlib
# Imports (VI): os, sys, re, pathlib
# Functions (EN): check_no_ml_inference, main
# Functions (VI): check_no_ml_inference, main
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
GOVERNANCE AI_PROCEDURE DOMAIN: STEP 2 - RULE-ONLY VERIFICATION
Service: ai-procedure-service
Verifies service operates in RULE-ONLY mode (NO ML INFERENCE)
"""
import os
import sys
import re
from pathlib import Path

def check_no_ml_inference():
    """Verify NO ML inference in ai-procedure-service"""
    root = Path(__file__).parent.parent.parent
    ai_service = root / "services" / "ai-procedure-service"
    
    if not ai_service.exists():
        print("   ⚠️  WARN: ai-procedure-service not found")
        return True
    
    # Check for inference keywords
    inference_patterns = [
        r'\.predict\(',
        r'\.fit\(',
        r'\.transform\(',
        r'model\.forward',
        r'torch\.',
        r'tensorflow\.',
        r'sklearn\.',
    ]
    
    violations = []
    
    for py_file in ai_service.rglob("*.py"):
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

def main():
    print("=" * 60)
    print("AI_PROCEDURE DOMAIN: STEP 2 - RULE-ONLY VERIFICATION")
    print("=" * 60)
    
    print(f"\n[CHECK] No ML inference...")
    result = check_no_ml_inference()
    
    if result:
        print("\n✅ AI_PROCEDURE DOMAIN: STEP 2 RULE-ONLY: PASS")
        return 0
    else:
        print("\n❌ AI_PROCEDURE DOMAIN: STEP 2 RULE-ONLY: FAIL")
        return 1

if __name__ == "__main__":
    sys.exit(main())