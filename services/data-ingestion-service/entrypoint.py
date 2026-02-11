# ============================================
# File: hccvn-runtime/services/data-ingestion-service/entrypoint.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): subprocess, sys, time, logging
# Imports (VI): subprocess, sys, time, logging
# Functions (EN): run_command, wait_for_db, main
# Functions (VI): run_command, wait_for_db, main
# Classes (EN): none
# Classes (VI): none
# Variables (EN): logger
# Variables (VI): logger
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
Docker entrypoint script for data-ingestion-service
EN: Runs migrations and starts the service
VI: Chạy di chuyển và khởi động dịch vụ
"""

import subprocess
import sys
import time
import logging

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
            logger.warning(f"Database not ready ({retry + 1}/{max_retries}): {str(e)}")
            retry += 1
            time.sleep(1)
    
    logger.error("❌ PostgreSQL did not become ready in time")
    return False

def main():
    """EN: Main entrypoint"""
    # Wait for database
    if not wait_for_db():
        sys.exit(1)
    
    # Run migrations
    logger.info("Running Alembic migrations...")
    if not run_command("alembic upgrade head"):
        logger.error("Migrations failed")
        sys.exit(1)
    
    logger.info("✅ Migrations completed")
    logger.info("🚀 Starting data-ingestion-service...")
    
    # Start FastAPI server
    run_command(
        "uvicorn app.main:app --host 0.0.0.0 --port 8082 --log-level info"
    )

if __name__ == "__main__":
    main()