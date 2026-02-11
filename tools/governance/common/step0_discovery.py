# ============================================
# File: hccvn-runtime/tools/governance/common/step0_discovery.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): os, sys, pathlib
# Imports (VI): os, sys, pathlib
# Functions (EN): discover
# Functions (VI): discover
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
GOVERNANCE COMMON: STEP 0 - WORKSPACE DISCOVERY
Domain: ALL (shared across all domains)
Discovers all services, Dockerfiles, migrations, frontend files
Zero assumptions - only reports what's found
"""
import os
import sys
from pathlib import Path

def discover():
    root = Path(__file__).parent.parent.parent
    print(f"ROOT: {root}")
    
    # Discover services
    services_dir = root / "services"
    if not services_dir.exists():
        print("❌ FAIL: services/ directory not found")
        sys.exit(1)
    
    services = [d.name for d in services_dir.iterdir() if d.is_dir() and not d.name.startswith('.')]
    print(f"✅ FOUND {len(services)} services: {', '.join(services)}")
    
    # Check Dockerfiles
    dockerfiles = []
    for svc in services:
        dockerfile = services_dir / svc / "Dockerfile"
        if dockerfile.exists():
            dockerfiles.append(f"services/{svc}/Dockerfile")
    
    frontend_dockerfile = root / "frontend-web" / "Dockerfile"
    if frontend_dockerfile.exists():
        dockerfiles.append("frontend-web/Dockerfile")
    
    print(f"✅ FOUND {len(dockerfiles)} Dockerfiles")
    
    # Check alembic migrations
    migrations = []
    for svc in services:
        alembic_dir = services_dir / svc / "alembic" / "versions"
        if alembic_dir.exists():
            count = len([f for f in alembic_dir.iterdir() if f.suffix == '.py' and not f.name.startswith('__')])
            migrations.append(f"{svc}: {count} migrations")
    
    print(f"✅ FOUND migrations in {len(migrations)} services:")
    for m in migrations:
        print(f"   - {m}")
    
    # Check frontend
    frontend_src = root / "frontend-web" / "src"
    if frontend_src.exists():
        tsx_files = list(frontend_src.rglob("*.tsx"))
        ts_files = list(frontend_src.rglob("*.ts"))
        print(f"✅ FOUND frontend: {len(tsx_files)} .tsx, {len(ts_files)} .ts files")
    
    # Check docker-compose
    compose_prod = root / "docker-compose.production.yml"
    if compose_prod.exists():
        print(f"✅ FOUND docker-compose.production.yml")
    else:
        print("⚠️  WARN: docker-compose.production.yml not found")
    
    print("\n✅ STEP 0 DISCOVERY: PASS")
    return 0

if __name__ == "__main__":
    sys.exit(discover())