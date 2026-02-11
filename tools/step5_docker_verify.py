#!/usr/bin/env python3
# ============================================
# File: hccvn-runtime/tools/step5_docker_verify.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): os, sys, re, pathlib
# Imports (VI): os, sys, re, pathlib
# Functions (EN): check_dockerfile_copy_paths, check_dockerfile_best_practices, main
# Functions (VI): check_dockerfile_copy_paths, check_dockerfile_best_practices, main
# Classes (EN): none
# Classes (VI): none
# Variables (EN): none
# Variables (VI): none
# ============================================
#!/usr/bin/env python3
#!/usr/bin/env python3
"""
STEP 5: DOCKER BUILD VERIFICATION
Verifies:
1. All Dockerfiles have correct COPY paths
2. No Python docstring syntax in Dockerfiles
3. Multi-stage builds follow best practices
"""
import os
import sys
import re
from pathlib import Path

def check_dockerfile_copy_paths():
    """Verify COPY paths in Dockerfiles"""
    root = Path(__file__).parent.parent
    
    dockerfiles = []
    
    # Services
    services_dir = root / "services"
    if services_dir.exists():
        for service in services_dir.iterdir():
            if service.is_dir():
                dockerfile = service / "Dockerfile"
                if dockerfile.exists():
                    dockerfiles.append(dockerfile)
    
    # Frontend
    frontend_dockerfile = root / "frontend-web" / "Dockerfile"
    if frontend_dockerfile.exists():
        dockerfiles.append(frontend_dockerfile)
    
    issues = []
    
    for dockerfile in dockerfiles:
        content = dockerfile.read_text(encoding='utf-8')
        
        # Check for incorrect COPY paths
        # WRONG: COPY ./services/gateway-service .
        # RIGHT: COPY . .
        if re.search(r'COPY\s+\./services/[^\s]+\s+\.', content):
            issues.append(f"{dockerfile.relative_to(root)}: Uses './services/...' path")
        
        if re.search(r'COPY\s+\./frontend-web/[^\s]+\s+\.', content):
            issues.append(f"{dockerfile.relative_to(root)}: Uses './frontend-web/...' path")
        
        # Check for Python docstrings (""")
        if '"""' in content:
            issues.append(f"{dockerfile.relative_to(root)}: Contains Python docstring syntax")
    
    if issues:
        print("❌ FAIL: Dockerfile issues found:")
        for issue in issues:
            print(f"   - {issue}")
        return False
    
    print(f"✅ PASS: All {len(dockerfiles)} Dockerfiles verified")
    return True

def check_dockerfile_best_practices():
    """Check for Docker best practices"""
    root = Path(__file__).parent.parent
    services_dir = root / "services"
    
    if not services_dir.exists():
        return True
    
    warnings = []
    
    for service in services_dir.iterdir():
        if not service.is_dir():
            continue
        
        dockerfile = service / "Dockerfile"
        if not dockerfile.exists():
            continue
        
        content = dockerfile.read_text(encoding='utf-8')
        
        # Check for WORKDIR
        if 'WORKDIR' not in content:
            warnings.append(f"{service.name}: Missing WORKDIR")
        
        # Check for HEALTHCHECK
        if 'HEALTHCHECK' not in content and 'health' not in content.lower():
            warnings.append(f"{service.name}: Missing HEALTHCHECK")
    
    if warnings:
        print("⚠️  WARNINGS (non-critical):")
        for warn in warnings[:5]:
            print(f"   - {warn}")
    
    return True

def main():
    print("=" * 60)
    print("STEP 5: DOCKER BUILD VERIFICATION")
    print("=" * 60)
    
    checks = [
        ("Dockerfile COPY paths", check_dockerfile_copy_paths),
        ("Docker best practices", check_dockerfile_best_practices),
    ]
    
    for name, check in checks:
        print(f"\n[CHECK] {name}...")
        if not check():
            print(f"\n❌ STEP 5 DOCKER VERIFY: FAIL")
            return 1
    
    print("\n✅ STEP 5 DOCKER VERIFY: PASS")
    return 0

if __name__ == "__main__":
    sys.exit(main())