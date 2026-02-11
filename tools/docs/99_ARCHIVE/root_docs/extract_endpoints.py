#!/usr/bin/env python3
# ============================================
# File: hccvn-runtime/tools/docs/99_ARCHIVE/root_docs/extract_endpoints.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): yaml, json, collections
# Imports (VI): yaml, json, collections
# Functions (EN): none
# Functions (VI): none
# Classes (EN): none
# Classes (VI): none
# Variables (EN): endpoints, by_service
# Variables (VI): endpoints, by_service
# ============================================
#!/usr/bin/env python3
#!/usr/bin/env python3
"""Extract backend endpoints from OpenAPI spec for contract checking."""

import yaml
import json
from collections import defaultdict

# Load OpenAPI spec
with open('docs/openapi/openapi.yaml', 'r', encoding='utf-8') as f:
    spec = yaml.safe_load(f)

# Extract endpoints (method + path + auth requirement)
endpoints = []
for path, path_item in spec.get('paths', {}).items():
    for method, operation in path_item.items():
        if method.upper() not in ['GET', 'POST', 'PUT', 'PATCH', 'DELETE']:
            continue
        
        # Check if requires auth
        requires_auth = True
        public_paths = ['/api/auth/register', '/api/auth/login', '/api/auth/activate', '/health', '/ready']
        if path in public_paths:
            requires_auth = False
        
        # Extract security requirements
        security = operation.get('security', [])
        if security:
            requires_auth = True
        elif 'security' not in operation:
            # Check global security
            if spec.get('security'):
                requires_auth = True
        
        # Get tags (services)
        tags = operation.get('tags', ['unknown'])
        
        endpoints.append({
            'method': method.upper(),
            'path': path,
            'operation_id': operation.get('operationId', 'unknown'),
            'tags': tags,
            'requires_auth': requires_auth,
            'summary': operation.get('summary', '')
        })

# Sort by service, method, path
endpoints.sort(key=lambda x: (x['tags'][0] if x['tags'] else '', x['method'], x['path']))

# Print summary
print("=" * 100)
print("BACKEND ENDPOINTS ENUMERATION")
print("=" * 100)
print(f"\nTotal Endpoints: {len(endpoints)}\n")

# Group by service
by_service = defaultdict(list)
for ep in endpoints:
    service = ep['tags'][0] if ep['tags'] else 'unknown'
    by_service[service].append(ep)

for service in sorted(by_service.keys()):
    eps = by_service[service]
    print(f"\n{service.upper()} ({len(eps)} endpoints)")
    print("-" * 100)
    for ep in eps:
        auth_str = "✓ AUTH" if ep['requires_auth'] else "PUBLIC"
        print(f"  {ep['method']:6} {ep['path']:50} [{auth_str:10}] - {ep['operation_id']}")

# Save to JSON for contract verification
with open('docs/backend-endpoints.json', 'w') as f:
    json.dump(endpoints, f, indent=2)

print("\n\n✓ Endpoints saved to docs/backend-endpoints.json")