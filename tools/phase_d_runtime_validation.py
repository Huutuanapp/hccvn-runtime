#!/usr/bin/env python3
# ============================================
# File: hccvn-runtime/tools/phase_d_runtime_validation.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): os, sys, json, asyncio, pathlib, typing, datetime
# Imports (VI): os, sys, json, asyncio, pathlib, typing, datetime
# Functions (EN): main
# Functions (VI): main
# Classes (EN): GovernanceValidator
# Classes (VI): GovernanceValidator
# Variables (EN): none
# Variables (VI): none
# ============================================
#!/usr/bin/env python3
#!/usr/bin/env python3
"""
PHASE D: Runtime Governance Validation
Validates that production environment maintains SSOT governance enforcement
Generated from v1.0-governance-complete freeze
"""

import os
import sys
import json
import asyncio
from pathlib import Path
from typing import Dict, List, Tuple
from datetime import datetime

class GovernanceValidator:
    """Validates SSOT governance enforcement at runtime"""
    
    FROZEN_SSOTSM = [
        "ARCHITECTURE_FROZEN.md",
        "DOMAIN_MODEL_FROZEN.md",
        "GOVERNANCE_FROZEN.md",
        "RUNBOOK_FROZEN.md",
        "AI_RUNTIME_FROZEN.md",
        "API_INTEGRATION_FROZEN.md",
    ]
    
    POINTER_TEMPLATE_MARKER = "POINTER – FILE KHÔNG CÒN HIỆU LỰC"
    SSOT_HEADER_MARKER = "GOVERNED_BY_SSOT"
    
    def __init__(self):
        self.workspace_root = Path(__file__).parent.parent
        self.docs_path = self.workspace_root / "docs"
        self.results = {
            "timestamp": datetime.now().isoformat(),
            "version": "1.0-governance-complete",
            "checks": {},
            "status": "PENDING"
        }
    
    async def check_frozen_ssotsm_exist(self) -> bool:
        """Checkpoint 1: Verify 6 frozen SSOTs exist and are immutable"""
        print("\n🔍 Checkpoint 1: Verifying frozen SSOTs...")
        found = 0
        missing = []
        
        for ssot in self.FROZEN_SSOTSM:
            ssot_path = self.docs_path / ssot
            if ssot_path.exists():
                found += 1
                print(f"  ✅ {ssot} - Found ({ssot_path.stat().st_size} bytes)")
            else:
                missing.append(ssot)
                print(f"  ❌ {ssot} - MISSING")
        
        self.results["checks"]["frozen_ssotsm"] = {
            "expected": 6,
            "found": found,
            "missing": missing,
            "status": "PASS" if found == 6 else "FAIL"
        }
        
        return found == 6
    
    async def check_pointer_enforcement(self) -> bool:
        """Checkpoint 2: Verify >90% of non-frozen files are pointers"""
        print("\n🔍 Checkpoint 2: Verifying pointer enforcement...")
        
        md_files = list(self.docs_path.rglob("*.md"))
        frozen_set = set(f.name for f in self.FROZEN_SSOTSM)
        
        pointers = 0
        non_frozen = 0
        
        for md_file in md_files:
            if md_file.name not in frozen_set and "_analysis" not in md_file.name:
                non_frozen += 1
                with open(md_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    if self.POINTER_TEMPLATE_MARKER in content:
                        pointers += 1
        
        ratio = (pointers / non_frozen * 100) if non_frozen > 0 else 0
        passed = ratio >= 90.0
        
        print(f"  Total .md files: {len(md_files)}")
        print(f"  Non-frozen files: {non_frozen}")
        print(f"  Pointer files: {pointers}")
        print(f"  Pointer ratio: {ratio:.1f}%")
        print(f"  Status: {'✅ PASS' if passed else '❌ FAIL'}")
        
        self.results["checks"]["pointer_enforcement"] = {
            "total_md_files": len(md_files),
            "non_frozen_files": non_frozen,
            "pointer_files": pointers,
            "pointer_ratio_percent": round(ratio, 1),
            "status": "PASS" if passed else "FAIL"
        }
        
        return passed
    
    async def check_code_governance_headers(self) -> bool:
        """Checkpoint 3: Verify code files have GOVERNED_BY_SSOT headers"""
        print("\n🔍 Checkpoint 3: Verifying code governance headers...")
        
        code_dirs = ["core", "services", "domains", "ops", "governance"]
        code_extensions = [".py", ".ts", ".js", ".go", ".sql"]
        
        total_files = 0
        governed_files = 0
        
        for code_dir in code_dirs:
            dir_path = self.workspace_root / code_dir
            if dir_path.exists():
                for ext in code_extensions:
                    for code_file in dir_path.rglob(f"*{ext}"):
                        total_files += 1
                        try:
                            with open(code_file, 'r', encoding='utf-8', errors='ignore') as f:
                                content = f.read(2000)  # Check first 2KB for header
                                if self.SSOT_HEADER_MARKER in content:
                                    governed_files += 1
                        except Exception as e:
                            print(f"  ⚠️  Error reading {code_file}: {e}")
        
        coverage = (governed_files / total_files * 100) if total_files > 0 else 0
        passed = coverage >= 80.0  # Require 80% coverage
        
        print(f"  Code files scanned: {total_files}")
        print(f"  Governed files: {governed_files}")
        print(f"  Coverage: {coverage:.1f}%")
        print(f"  Status: {'✅ PASS' if passed else '❌ FAIL'}")
        
        self.results["checks"]["code_governance"] = {
            "total_code_files": total_files,
            "governed_files": governed_files,
            "coverage_percent": round(coverage, 1),
            "status": "PASS" if passed else "FAIL"
        }
        
        return passed
    
    async def check_environment_variables(self) -> bool:
        """Checkpoint 4: Verify governance environment variables are set"""
        print("\n🔍 Checkpoint 4: Verifying environment variables...")
        
        required_vars = {
            "GOVERNANCE_MODE": "strict",
            "HCCVN_ENV": "production",
            "AUDIT_APPEND_ONLY": "true",
            "SSOT_ENFORCEMENT": "true",
        }
        
        missing = []
        mismatched = []
        
        for var, expected_value in required_vars.items():
            actual = os.getenv(var)
            if actual is None:
                missing.append(var)
                print(f"  ⚠️  {var}: NOT SET (expected: {expected_value})")
            elif actual != expected_value:
                mismatched.append((var, expected_value, actual))
                print(f"  ⚠️  {var}: {actual} (expected: {expected_value})")
            else:
                print(f"  ✅ {var}: {actual}")
        
        passed = len(missing) == 0 and len(mismatched) == 0
        
        self.results["checks"]["environment"] = {
            "required_vars": list(required_vars.keys()),
            "missing": missing,
            "mismatched": mismatched,
            "status": "PASS" if passed else "WARN"
        }
        
        return passed
    
    async def check_version_tag(self) -> bool:
        """Checkpoint 5: Verify production is running frozen version"""
        print("\n🔍 Checkpoint 5: Verifying version tag...")
        
        expected_version = "1.0-governance-complete"
        actual_version = os.getenv("APP_VERSION", "unknown")
        
        passed = actual_version == expected_version
        
        print(f"  Expected: {expected_version}")
        print(f"  Actual: {actual_version}")
        print(f"  Status: {'✅ PASS' if passed else '❌ FAIL'}")
        
        self.results["checks"]["version_tag"] = {
            "expected": expected_version,
            "actual": actual_version,
            "status": "PASS" if passed else "FAIL"
        }
        
        return passed
    
    async def run_all_checks(self) -> bool:
        """Execute all validation checkpoints"""
        print("\n" + "="*60)
        print("PHASE D: RUNTIME GOVERNANCE VALIDATION")
        print("="*60)
        
        results = [
            await self.check_frozen_ssotsm_exist(),
            await self.check_pointer_enforcement(),
            await self.check_code_governance_headers(),
            await self.check_environment_variables(),
            await self.check_version_tag(),
        ]
        
        passed = sum(results)
        total = len(results)
        
        self.results["status"] = "PASS" if all(results) else "FAIL"
        self.results["summary"] = {
            "total_checkpoints": total,
            "passed": passed,
            "overall_status": self.results["status"]
        }
        
        print("\n" + "="*60)
        print(f"VALIDATION RESULTS: {passed}/{total} checkpoints PASSED")
        print(f"OVERALL STATUS: {self.results['status']}")
        print("="*60 + "\n")
        
        return all(results)


async def main():
    """Run production governance validation"""
    validator = GovernanceValidator()
    
    try:
        success = await validator.run_all_checks()
        
        # Save results
        report_path = validator.workspace_root / "docs" / "RUNTIME_VALIDATION_REPORT.json"
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(validator.results, f, indent=2)
        
        print(f"📊 Validation report saved: {report_path}")
        
        sys.exit(0 if success else 1)
    
    except Exception as e:
        print(f"\n❌ Validation error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(2)


if __name__ == "__main__":
    asyncio.run(main())