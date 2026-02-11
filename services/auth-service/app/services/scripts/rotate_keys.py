# ============================================
# File: hccvn-runtime/services/auth-service/app/services/scripts/rotate_keys.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): cryptography.hazmat.primitives.asymmetric, cryptography.hazmat.primitives, pathlib, logging
# Imports (VI): cryptography.hazmat.primitives.asymmetric, cryptography.hazmat.primitives, pathlib, logging
# Functions (EN): none
# Functions (VI): none
# Classes (EN): none
# Classes (VI): none
# Variables (EN): KEY_DIR, logger, private_key, public_key
# Variables (VI): KEY_DIR, logger, private_key, public_key
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File: services/auth-service/scripts/rotate_keys.py
"""
RSA Key Rotation Script

EN:
- Generate new RSA key pair for JWT signing.

VI:
- Sinh cặp khoá RSA mới cho JWT.
"""

from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
from pathlib import Path
import logging

KEY_DIR = Path("app/core/keys/active")
KEY_DIR.mkdir(parents=True, exist_ok=True)
logger = logging.getLogger(__name__)

private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
public_key = private_key.public_key()

(KEY_DIR / "private.pem").write_bytes(
    private_key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    )
)

(KEY_DIR / "public.pem").write_bytes(
    public_key.public_bytes(
        serialization.Encoding.PEM,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    )
)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    logger.info("✅ RSA key rotation completed")
