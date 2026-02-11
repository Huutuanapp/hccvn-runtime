# ============================================
# File: hccvn-runtime/tools/scripts/extract_service_openapi.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): sys, json, os, pathlib
# Imports (VI): sys, json, os, pathlib
# Functions (EN): none
# Functions (VI): none
# Classes (EN): none
# Classes (VI): none
# Variables (EN): service_name, PROJECT_ROOT, service_dir
# Variables (VI): service_name, PROJECT_ROOT, service_dir
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: scripts/extract_service_openapi.py
Purpose: Extract OpenAPI from a single service (no cross-contamination)
Usage: python scripts/extract_service_openapi.py <service-name>
"""

import sys
import json
import os
from pathlib import Path

# Set minimal environment variables to avoid validation errors
os.environ.setdefault("ENV", "development")
os.environ.setdefault("DEBUG", "True")
os.environ.setdefault("PORT", "8000")
os.environ.setdefault("POSTGRES_HOST", "localhost")
os.environ.setdefault("POSTGRES_PORT", "5432")
os.environ.setdefault("POSTGRES_USER", "postgres")
os.environ.setdefault("POSTGRES_PASSWORD", "password")
os.environ.setdefault("POSTGRES_DB", "hccvn_ai")
os.environ.setdefault("JWT_SECRET_KEY", "dev-secret-key-for-openapi-extraction-only")
os.environ.setdefault("DATABASE_URL", "postgresql://postgres:password@localhost:5432/hccvn_ai")

# Get service name from command line
if len(sys.argv) < 2:
    print("Usage: python extract_service_openapi.py <service-name>")
    sys.exit(1)

service_name = sys.argv[1]

# Set up paths
PROJECT_ROOT = Path(__file__).parent.parent
service_dir = PROJECT_ROOT / "services" / service_name

# Add service to path
sys.path.insert(0, str(service_dir))

# Import and extract
try:
    from app.main import app
    
    # Get OpenAPI schema
    openapi_schema = app.openapi()
    
    # Write to temp file
    output_file = PROJECT_ROOT / "docs" / "openapi" / f"{service_name}.json"
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(openapi_schema, f, indent=2, ensure_ascii=False)
    
    print(f"SUCCESS: {service_name}")
    print(f"Paths: {len(openapi_schema.get('paths', {}))}")
    print(f"Output: {output_file}")
    
except Exception as e:
    print(f"ERROR: {service_name}")
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)