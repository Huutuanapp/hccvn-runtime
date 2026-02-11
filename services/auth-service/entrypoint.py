# ============================================
# File: hccvn-runtime/services/auth-service/entrypoint.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): subprocess, sys, time, logging, os
# Imports (VI): subprocess, sys, time, logging, os
# Functions (EN): run_command, wait_for_db, run_migrations, start_service
# Functions (VI): run_command, wait_for_db, run_migrations, start_service
# Classes (EN): none
# Classes (VI): none
# Variables (EN): logger
# Variables (VI): logger
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
Docker entrypoint script for auth-service
EN: Runs migrations and starts the service
VI: Chạy di chuyển và khởi động dịch vụ
"""

import subprocess
import sys
import time
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_command(cmd):
    """EN: Run shell command"""
    logger.info(f"Running: {cmd}")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        logger.error(f"Command failed: {result.stderr}")
        return False
    return True

def wait_for_db():
    """EN: Wait for PostgreSQL to be ready"""
    logger.info("Waiting for PostgreSQL...")
    max_retries = 30
    retry = 0
    
    while retry < max_retries:
        try:
            from sqlalchemy import text
            from app.core.database import SessionLocal
            db = SessionLocal()
            db.execute(text("SELECT 1"))
            db.close()
            logger.info("✅ PostgreSQL is ready")
            return True
        except Exception as e:
            retry += 1
            logger.warning(f"PostgreSQL not ready ({retry}/{max_retries}): {str(e)}")
            time.sleep(1)
    
    logger.error("❌ PostgreSQL failed to become ready")
    return False

def run_migrations():
    """EN: Run Alembic migrations"""
    if not wait_for_db():
        logger.error("Cannot proceed with migrations - DB not ready")
        return False
    
    logger.info("🔄 Running Alembic migrations...")
    if not run_command("alembic upgrade head"):
        logger.error("❌ Migrations failed")
        return False
    
    logger.info("✅ Migrations completed successfully")
    return True

def start_service():
    """EN: Start the FastAPI service"""
    logger.info("🚀 Starting auth-service...")
    workers = os.getenv("WORKERS", "2")
    port = os.getenv("PORT", "8001")
    
    cmd = f"uvicorn app.main:app --host 0.0.0.0 --port {port} --workers {workers}"
    
    result = subprocess.run(cmd, shell=True)
    return result.returncode == 0

if __name__ == "__main__":
    try:
        # Run migrations
        if not run_migrations():
            logger.error("❌ Service startup failed due to migration errors")
            sys.exit(1)
        
        # Start service
        if not start_service():
            logger.error("❌ Service startup failed")
            sys.exit(1)
    except KeyboardInterrupt:
        logger.info("⏹️  Service stopped by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"❌ Unexpected error: {str(e)}")
        sys.exit(1)