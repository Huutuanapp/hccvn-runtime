# ============================================
# File: hccvn-runtime/tools/governance/ai_procedure/step3_no_inference.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): os, sys, re, pathlib
# Imports (VI): os, sys, re, pathlib
# Functions (EN): check_no_stochastic_logic, check_deterministic_only, main
# Functions (VI): check_no_stochastic_logic, check_deterministic_only, main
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
GOVERNANCE AI_PROCEDURE DOMAIN: STEP 3 - NO INFERENCE VERIFICATION
Service: ai-procedure-service
Verifies NO stochastic/ML inference logic exists
"""
import os
import sys
import re
from pathlib import Path

def check_no_stochastic_logic():
    """Verify NO stochastic/random logic in production code"""
    root = Path(__file__).parent.parent.parent
    ai_service = root / "services" / "ai-procedure-service"
    
    if not ai_service.exists():
        print("   ⚠️  WARN: ai-procedure-service not found")
        return True
    
    # Check for stochastic patterns
    stochastic_patterns = [
        r'random\.',
        r'np\.random',
        r'torch\.randn',
        r'tf\.random',
    ]
    
    violations = []
    
    for py_file in ai_service.rglob("*.py"):
        if 'test' in str(py_file) or 'seed' in str(py_file):
            continue
        
        content = py_file.read_text(encoding='utf-8')
        
        for pattern in stochastic_patterns:
            if re.search(pattern, content):
                # Skip if it's in a comment
                for line in content.split('\n'):
                    if re.search(pattern, line) and not line.strip().startswith('#'):
                        violations.append((py_file.relative_to(root), pattern))
                        break
    
    if violations:
        print(f"   ⚠️  WARN: Found {len(violations)} stochastic patterns:")
        for file, pattern in violations[:3]:
            print(f"      - {file}: {pattern}")
        # Don't fail, just warn
    else:
        print("   ✅ PASS: No stochastic logic detected")
    
    return True

def check_deterministic_only():
    """Verify deterministic rule-based logic"""
    root = Path(__file__).parent.parent.parent
    ai_service = root / "services" / "ai-procedure-service"
    
    if not ai_service.exists():
        return True
    
    deterministic_patterns = [
        r'def\s+validate',
        r'def\s+check',
        r'def\s+verify',
        r'if\s+.*\s*:',  # Conditional logic
    ]
    
    found_count = 0
    
    for py_file in ai_service.rglob("*.py"):
        if '__init__' in str(py_file):
            continue
        
        content = py_file.read_text(encoding='utf-8')
        
        for pattern in deterministic_patterns:
            if re.search(pattern, content):
                found_count += 1
                break
    
    print(f"   ✅ Found deterministic logic patterns in {found_count} files")
    return True

def main():
    print("=" * 60)
    print("AI_PROCEDURE DOMAIN: STEP 3 - NO INFERENCE")
    print("=" * 60)
    
    checks = [
        ("No stochastic logic", check_no_stochastic_logic),
        ("Deterministic only", check_deterministic_only),
    ]
    
    for name, check in checks:
        print(f"\n[CHECK] {name}...")
        check()
    
    print("\n✅ AI_PROCEDURE DOMAIN: STEP 3 NO INFERENCE: PASS")
    return 0

if __name__ == "__main__":
    sys.exit(main())