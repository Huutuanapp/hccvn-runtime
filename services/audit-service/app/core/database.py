# ============================================
# File: hccvn-runtime/services/audit-service/app/core/database.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): sqlalchemy, sqlalchemy.orm, os
# Imports (VI): sqlalchemy, sqlalchemy.orm, os
# Functions (EN): none
# Functions (VI): none
# Classes (EN): none
# Classes (VI): none
# Variables (EN): DATABASE_URL, engine, SessionLocal, Base
# Variables (VI): DATABASE_URL, engine, SessionLocal, Base
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/audit-service/app/core/database.py

EN:
Database configuration using SQLAlchemy (PostgreSQL).

VI:
Cấu hình database PostgreSQL bằng SQLAlchemy.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://audit:audit@localhost:5432/audit_db"
)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()