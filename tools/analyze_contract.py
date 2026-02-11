#!/usr/bin/env python3
# ============================================
# File: hccvn-runtime/tools/analyze_contract.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): re, os, json, pathlib, collections
# Imports (VI): re, os, json, pathlib, collections
# Functions (EN): none
# Functions (VI): none
# Classes (EN): none
# Classes (VI): none
# Variables (EN): patterns, frontend_dir, api_calls, backend_paths, frontend_paths, unused, report
# Variables (VI): patterns, frontend_dir, api_calls, backend_paths, frontend_paths, unused, report
# ============================================
#!/usr/bin/env python3
#!/usr/bin/env python3
"""Scan frontend source code for API endpoint usage."""

import re
import os
import json
from pathlib import Path
from collections import defaultdict

# Patterns to find API calls
patterns = [
    r'\.post\(["\']([^"\']+)["\']',
    r'\.get\(["\']([^"\']+)["\']',
    r'\.put\(["\']([^"\']+)["\']',
    r'\.patch\(["\']([^"\']+)["\']',
    r'\.delete\(["\']([^"\']+)["\']',
    r'fetch\(["\']([^"\']+)["\']',
    r'fetch\(["\']([^"\']+)"',
    r'axios\.(get|post|put|patch|delete)\(["\']([^"\']+)["\']',
    r'/api/[a-zA-Z0-9/_-]+',
]

# Scan frontend source
frontend_dir = Path('frontend-web/src')
api_calls = defaultdict(set)

for py_file in frontend_dir.rglob('*.ts'):
    try:
        with open(py_file, 'r', encoding='utf-8') as f:
            content = f.read()
            
        for pattern in patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                # Extract path
                if isinstance(match, tuple):
                    path = match[-1]
                else:
                    path = match
                
                # Filter out false positives
                if path and path.startswith('/api/') and len(path) > 5:
                    # Normalize path (remove query strings)
                    path = path.split('?')[0].split('#')[0]
                    api_calls['frontend_endpoints'].add(path)
    except:
        pass

# Load backend endpoints
with open('docs/backend-endpoints.json', 'r') as f:
    backend_endpoints = json.load(f)

backend_paths = {f"{ep['method']} {ep['path']}" for ep in backend_endpoints}
frontend_paths = api_calls['frontend_endpoints']

# Analyze coverage
print("=" * 100)
print("FRONTEND ↔ BACKEND CONTRACT ANALYSIS")
print("=" * 100)
print(f"\nBackend Endpoints: {len(backend_endpoints)}")
print(f"Frontend API Calls Found: {len(frontend_paths)}\n")

# Check for unused backend endpoints
print("\nBACKEND ENDPOINTS STATUS:")
print("-" * 100)

unused = []
for ep in backend_endpoints:
    full_path = f"{ep['method']} {ep['path']}"
    # Check if any frontend call matches (loose matching)
    is_used = any(ep['path'] in call for call in frontend_paths)
    
    status = "✓ USED  " if is_used else "⚠ UNUSED"
    print(f"  {status} {ep['method']:6} {ep['path']:50}")
    
    if not is_used:
        unused.append(ep)

print(f"\n\nSummary:")
print(f"  Used:   {len(backend_endpoints) - len(unused)}/{len(backend_endpoints)}")
print(f"  Unused: {len(unused)}")

if unused:
    print(f"\nUnused Backend Endpoints:")
    for ep in unused:
        print(f"  - {ep['method']:6} {ep['path']:50} ({ep['operation_id']})")

# Save report
report = {
    'backend_endpoints': backend_endpoints,
    'frontend_paths_found': list(frontend_paths),
    'unused_endpoints': unused,
    'coverage': f"{len(backend_endpoints) - len(unused)}/{len(backend_endpoints)}"
}

with open('docs/FRONTEND_BACKEND_CONTRACT.json', 'w') as f:
    json.dump(report, f, indent=2)

print("\n✓ Contract analysis saved to docs/FRONTEND_BACKEND_CONTRACT.json")