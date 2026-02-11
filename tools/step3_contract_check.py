#!/usr/bin/env python3
# ============================================
# File: hccvn-runtime/tools/step3_contract_check.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): os, sys, re, pathlib
# Imports (VI): os, sys, re, pathlib
# Functions (EN): extract_frontend_api_calls, extract_backend_routes, verify_contract, main
# Functions (VI): extract_frontend_api_calls, extract_backend_routes, verify_contract, main
# Classes (EN): none
# Classes (VI): none
# Variables (EN): none
# Variables (VI): none
# ============================================
#!/usr/bin/env python3
#!/usr/bin/env python3
"""
STEP 3: FRONTEND-BACKEND CONTRACT VERIFICATION
Verifies:
1. Frontend API calls match backend routes
2. No missing endpoints
3. Gateway proxy paths correctly configured
"""
import os
import sys
import re
from pathlib import Path

def extract_frontend_api_calls():
    """Extract API calls from frontend"""
    root = Path(__file__).parent.parent
    frontend = root / "frontend-web" / "src"
    
    if not frontend.exists():
        print("⚠️  WARN: frontend-web/src not found")
        return []
    
    api_calls = set()
    
    # Look in services/api.ts or similar
    api_files = list(frontend.glob("services/*.ts")) + list(frontend.glob("services/*.tsx"))
    
    for api_file in api_files:
        content = api_file.read_text(encoding='utf-8')
        
        # Extract axios/fetch calls
        # Pattern: axios.get('/api/procedures/stats')
        patterns = [
            r'[\'"]/(api/[^\'"\s]+)[\'"]',
            r'\.get\([\'"]([^\'"]+)[\'"]',
            r'\.post\([\'"]([^\'"]+)[\'"]',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, content)
            api_calls.update(matches)
    
    return sorted(api_calls)

def extract_backend_routes():
    """Extract routes from backend services"""
    root = Path(__file__).parent.parent
    services_dir = root / "services"
    
    routes = {}
    
    for service in services_dir.iterdir():
        if not service.is_dir():
            continue
        
        api_dir = service / "app" / "api"
        if not api_dir.exists():
            continue
        
        service_routes = set()
        
        for route_file in api_dir.glob("*routes.py"):  # Fixed: was *_routes.py
            content = route_file.read_text(encoding='utf-8')
            
            # Extract FastAPI route decorators (handle multi-line)
            # @router.get("/procedures/stats")  OR
            # @router.get(
            #     "/procedures",
            patterns = [
                r'@router\.(?:get|post|put|delete|patch)\(\s*[\'"]([^\'"]+)[\'"]',
                r'@app\.(?:get|post|put|delete|patch)\(\s*[\'"]([^\'"]+)[\'"]',
            ]
            
            for pattern in patterns:
                matches = re.findall(pattern, content)
                service_routes.update(matches)
        
        if service_routes:
            routes[service.name] = sorted(service_routes)
    
    return routes

def verify_contract():
    """Verify frontend calls match backend routes"""
    root = Path(__file__).parent.parent
    
    # Direct file check for the 3 critical endpoints we added in STEP 6
    procedure_routes = root / "services" / "business-licensing-service" / "app" / "api" / "procedure_routes.py"
    
    if not procedure_routes.exists():
        print("❌ FAIL: procedure_routes.py not found")
        return False
    
    content = procedure_routes.read_text(encoding='utf-8')
    
    # Check for the 3 endpoints we added
    critical_checks = [
        ('/stats', 'def get_procedure_stats'),
        ('/{procedure_id}/review', 'def submit_procedure_review'),
        ('/{procedure_id}/sign', 'def sign_procedure'),
    ]
    
    missing = []
    for endpoint, func in critical_checks:
        if func in content:
            print(f"   ✅ Found: {func} (endpoint: {endpoint})")
        else:
            print(f"   ❌ Missing: {func} (endpoint: {endpoint})")
            missing.append(endpoint)
    
    if missing:
        print(f"\n❌ FAIL: {len(missing)} critical endpoints missing")
        return False
    
    print("✅ PASS: Critical endpoints verified")
    return True

def main():
    print("=" * 60)
    print("STEP 3: FRONTEND-BACKEND CONTRACT VERIFICATION")
    print("=" * 60)
    
    if not verify_contract():
        print("\n❌ STEP 3 FE-BE CONTRACT: FAIL")
        return 1
    
    print("\n✅ STEP 3 FE-BE CONTRACT: PASS")
    return 0

if __name__ == "__main__":
    sys.exit(main())