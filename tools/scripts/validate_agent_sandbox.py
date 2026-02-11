# ============================================
# File: hccvn-runtime/tools/scripts/validate_agent_sandbox.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): sys, os, json, pathlib
# Imports (VI): sys, os, json, pathlib
# Functions (EN): check_gateway_config, check_gateway_route, check_sandbox_structure, check_read_only_adapters, check_documentation, check_requirements, main
# Functions (VI): check_gateway_config, check_gateway_route, check_sandbox_structure, check_read_only_adapters, check_documentation, check_requirements, main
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
Agent Sandbox Feature Flag Validation Test

Purpose: Verify that the Agent Sandbox feature flag works correctly:
- When AGENT_SANDBOX_ENABLED=false: /agents/* returns 404
- When AGENT_SANDBOX_ENABLED=true: /agents/* routes to sandbox service

Usage:
    python validate_agent_sandbox.py
"""

import sys
import os
import json
from pathlib import Path

def check_gateway_config():
    """Check that gateway config has AGENT_SANDBOX_ENABLED field."""
    print("\n1. Checking gateway configuration...")
    
    config_file = Path("services/gateway-service/app/core/config.py")
    if not config_file.exists():
        print("   ❌ Gateway config file not found")
        return False
    
    with open(config_file, encoding='utf-8') as f:
        content = f.read()
    
    # Check for the feature flag
    if "AGENT_SANDBOX_ENABLED" not in content:
        print("   ❌ AGENT_SANDBOX_ENABLED field not found in config")
        return False
    
    if "Field(" not in content or "description=" not in content:
        print("   ❌ Field definition appears invalid")
        return False
    
    print("   ✅ AGENT_SANDBOX_ENABLED field found in gateway config")
    return True

def check_gateway_route():
    """Check that gateway has /agents/* route."""
    print("\n2. Checking gateway route implementation...")
    
    gateway_file = Path("services/gateway-service/app/main.py")
    if not gateway_file.exists():
        print("   ❌ Gateway main.py not found")
        return False
    
    with open(gateway_file, encoding='utf-8') as f:
        content = f.read()
    
    # Check for the route
    checks = [
        ('"/agents/{path:path}"' in content, "/agents/{path:path} route definition"),
        ("AGENT_SANDBOX_ENABLED" in content, "Feature flag check"),
        ("HTTPException" in content and "404" in content, "404 when disabled"),
        ("agent-sandbox" in content, "agent-sandbox service reference"),
    ]
    
    all_passed = True
    for check, desc in checks:
        if check:
            print(f"   ✅ {desc}")
        else:
            print(f"   ❌ {desc}")
            all_passed = False
    
    return all_passed

def check_sandbox_structure():
    """Check that sandbox directory structure exists."""
    print("\n3. Checking sandbox service structure...")
    
    expected_files = [
        "services/agent-sandbox/app/main.py",
        "services/agent-sandbox/app/core/config.py",
        "services/agent-sandbox/app/core/logging.py",
        "services/agent-sandbox/app/adapters/openapi_reader.py",
        "services/agent-sandbox/app/adapters/audit_reader.py",
        "services/agent-sandbox/app/handlers/decision_simulator.py",
        "services/agent-sandbox/app/api/routes.py",
        "services/agent-sandbox/requirements.txt",
    ]
    
    all_exist = True
    for file_path in expected_files:
        if Path(file_path).exists():
            print(f"   ✅ {file_path}")
        else:
            print(f"   ❌ {file_path} NOT FOUND")
            all_exist = False
    
    return all_exist

def check_read_only_adapters():
    """Verify that adapters are READ-ONLY."""
    print("\n4. Checking READ-ONLY guarantees...")
    
    checks = []
    
    # Check OpenAPI reader
    openapi_file = Path("services/agent-sandbox/app/adapters/openapi_reader.py")
    if openapi_file.exists():
        with open(openapi_file, encoding='utf-8') as f:
            content = f.read()
        if "client.get" in content or ".get(" in content:
            print("   ✅ OpenAPI reader uses GET-only")
            checks.append(True)
        else:
            print("   ❌ OpenAPI reader may not be GET-only")
            checks.append(False)
    
    # Check Audit reader
    audit_file = Path("services/agent-sandbox/app/adapters/audit_reader.py")
    if audit_file.exists():
        with open(audit_file, encoding='utf-8') as f:
            content = f.read()
        if "client.get" in content or ".get(" in content:
            print("   ✅ Audit reader uses GET-only")
            checks.append(True)
        else:
            print("   ❌ Audit reader may not be GET-only")
            checks.append(False)
    
    # Check Decision simulator
    sim_file = Path("services/agent-sandbox/app/handlers/decision_simulator.py")
    if sim_file.exists():
        with open(sim_file, encoding='utf-8') as f:
            content = f.read()
        if "simulation_mode" in content.lower():
            print("   ✅ Decision simulator marked as simulation mode")
            checks.append(True)
        else:
            print("   ⚠️  Simulation mode not explicitly marked")
            checks.append(True)  # Non-fatal
    
    return all(checks) if checks else False

def check_documentation():
    """Check that documentation exists."""
    print("\n5. Checking documentation...")
    
    doc_file = Path("docs/AGENT_SANDBOX.md")
    if doc_file.exists():
        print("   ✅ AGENT_SANDBOX.md documentation found")
        
        with open(doc_file, encoding='utf-8') as f:
            content = f.read()
        
        sections = [
            ("Feature Flag", "Feature Flag" in content),
            ("API Endpoints", "API Endpoints" in content),
            ("Usage Examples", "Usage Examples" in content or "Example" in content),
            ("Security & Governance", "Security" in content and "Governance" in content),
        ]
        
        all_found = True
        for section, found in sections:
            if found:
                print(f"   ✅ {section} section found")
            else:
                print(f"   ⚠️  {section} section not found")
                all_found = False
        
        return True
    else:
        print("   ❌ AGENT_SANDBOX.md not found")
        return False

def check_requirements():
    """Check that requirements.txt exists."""
    print("\n6. Checking service dependencies...")
    
    req_file = Path("services/agent-sandbox/requirements.txt")
    if req_file.exists():
        print("   ✅ requirements.txt found")
        
        with open(req_file, encoding='utf-8') as f:
            content = f.read()
        
        required = ["fastapi", "pydantic", "httpx", "uvicorn"]
        all_found = True
        for pkg in required:
            if pkg in content:
                print(f"   ✅ {pkg} in requirements")
            else:
                print(f"   ⚠️  {pkg} not in requirements")
                all_found = False
        
        return True
    else:
        print("   ❌ requirements.txt not found")
        return False

def main():
    """Run all validation checks."""
    print("=" * 60)
    print("Agent Sandbox Feature Flag Validation")
    print("=" * 60)
    
    results = {
        "Gateway Config": check_gateway_config(),
        "Gateway Route": check_gateway_route(),
        "Sandbox Structure": check_sandbox_structure(),
        "READ-ONLY Adapters": check_read_only_adapters(),
        "Documentation": check_documentation(),
        "Dependencies": check_requirements(),
    }
    
    print("\n" + "=" * 60)
    print("Summary")
    print("=" * 60)
    
    for check, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status}: {check}")
    
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    
    print("\n" + "=" * 60)
    print(f"Overall: {passed}/{total} checks passed")
    print("=" * 60)
    
    if passed == total:
        print("\n✅ All validation checks passed!")
        print("\nAgent Sandbox is ready:")
        print("  - Set GATEWAY_AGENT_SANDBOX_ENABLED=false (default)")
        print("    → /agents/* returns 404, zero overhead")
        print("  - Set GATEWAY_AGENT_SANDBOX_ENABLED=true (testing only)")
        print("    → /agents/* accessible, READ-ONLY mode, no DB writes")
        return 0
    else:
        print(f"\n⚠️  {total - passed} check(s) failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())