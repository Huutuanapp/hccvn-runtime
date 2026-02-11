# ============================================
# File: hccvn-runtime/services/data-ingestion-service/app/core/db.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): sqlalchemy, sqlalchemy.orm, settings
# Imports (VI): sqlalchemy, sqlalchemy.orm, settings
# Functions (EN): get_session
# Functions (VI): get_session
# Classes (EN): none
# Classes (VI): none
# Variables (EN): settings, engine, SessionLocal, Base
# Variables (VI): settings, engine, SessionLocal, Base
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.settings import get_settings

settings = get_settings()
engine = create_engine(settings.DATABASE_URL, future=True)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, future=True)
Base = declarative_base()


def get_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
