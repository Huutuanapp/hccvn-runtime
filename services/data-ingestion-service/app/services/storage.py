# ============================================
# File: hccvn-runtime/services/data-ingestion-service/app/services/storage.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): os, pathlib, typing, hashlib, settings
# Imports (VI): os, pathlib, typing, hashlib, settings
# Functions (EN): ensure_storage_root, compute_checksum, build_storage_path, save_file
# Functions (VI): ensure_storage_root, compute_checksum, build_storage_path, save_file
# Classes (EN): none
# Classes (VI): none
# Variables (EN): settings
# Variables (VI): settings
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
import os
from pathlib import Path
from typing import Tuple
from hashlib import sha256

from app.core.settings import get_settings

settings = get_settings()


def ensure_storage_root() -> Path:
    root = Path(settings.STORAGE_ROOT)
    root.mkdir(parents=True, exist_ok=True)
    return root


def compute_checksum(content: bytes) -> str:
    return sha256(content).hexdigest()


def build_storage_path(checksum: str, filename: str) -> Path:
    root = ensure_storage_root()
    subdir = root / checksum[:2]
    subdir.mkdir(parents=True, exist_ok=True)
    return subdir / filename


def save_file(content: bytes, filename: str) -> Tuple[str, Path]:
    checksum = compute_checksum(content)
    path = build_storage_path(checksum, filename)
    path.write_bytes(content)
    return checksum, path
