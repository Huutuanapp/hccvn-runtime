#!/usr/bin/env python
# ============================================
# File: hccvn-runtime/tools/test_production_env.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): sys, os, dotenv, app.core.config
# Imports (VI): sys, os, dotenv, app.core.config
# Functions (EN): none
# Functions (VI): none
# Classes (EN): none
# Classes (VI): none
# Variables (EN): none
# Variables (VI): none
# ============================================
#!/usr/bin/env python
#!/usr/bin/env python
"""Test production environment file validation"""

import sys
import os
sys.path.insert(0, r"D:\HCCVN-AI\services\gateway-service")

# Load .env.production
from dotenv import load_dotenv
load_dotenv(r"D:\HCCVN-AI\services\gateway-service\.env.production")

from app.core.config import Settings

try:
    s = Settings()
    print(f"✓ Production config loaded successfully")
    print(f"  ENV: {s.ENV}")
    print(f"  TRUST_PROXY_HEADERS: {s.TRUST_PROXY_HEADERS}")
    print(f"  ALLOWED_ORIGINS count: {len(s.allowed_origins_list)}")
    print(f"  ALLOWED_ORIGINS: {s.allowed_origins_list}")
    print(f"  SECURE_COOKIES: {s.SECURE_COOKIES}")
    print(f"\n✓✓✓ Production environment file VALID")
except Exception as e:
    print(f"✗ Production config failed: {e}")
    sys.exit(1)