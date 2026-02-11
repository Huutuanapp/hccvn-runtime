# ============================================
# File: hccvn-runtime/services/auth-service/app/api/jwks_routes.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, pathlib, cryptography.hazmat.primitives, jose.utils
# Imports (VI): fastapi, pathlib, cryptography.hazmat.primitives, jose.utils
# Functions (EN): _rsa_to_jwk, jwks
# Functions (VI): _rsa_to_jwk, jwks
# Classes (EN): none
# Classes (VI): none
# Variables (EN): router, KEYS_DIR
# Variables (VI): router, KEYS_DIR
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
from fastapi import APIRouter
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from jose.utils import base64url_encode

router = APIRouter(tags=["jwks"])
KEYS_DIR = Path("app/keys")


def _rsa_to_jwk(public_pem: str, kid: str) -> dict:
    """Convert PEM public key to JWK format for JWKS endpoint."""
    from cryptography.hazmat.backends import default_backend
    
    # Load public key from PEM
    public_key = serialization.load_pem_public_key(
        public_pem.encode(), 
        backend=default_backend()
    )
    
    # Extract RSA public numbers
    public_numbers = public_key.public_numbers()
    
    # Convert to base64url
    n = base64url_encode(
        public_numbers.n.to_bytes((public_numbers.n.bit_length() + 7) // 8, "big")
    ).decode()
    e = base64url_encode(
        public_numbers.e.to_bytes((public_numbers.e.bit_length() + 7) // 8, "big")
    ).decode()

    return {"kty": "RSA", "use": "sig", "alg": "RS256", "kid": kid, "n": n, "e": e}


@router.get("/.well-known/jwks.json")
def jwks():
    """Return JWKS (JSON Web Key Set) with active public keys."""
    try:
        keys = []

        active = KEYS_DIR / "active"
        kid_path = active / "key_id.txt"
        public_path = active / "public.pem"
        
        if not kid_path.exists():
            raise FileNotFoundError(f"Key ID file not found: {kid_path}")
        if not public_path.exists():
            raise FileNotFoundError(f"Public key file not found: {public_path}")
        
        active_kid = kid_path.read_text().strip()
        if not active_kid:
            raise ValueError("Key ID file is empty")
        
        public_key = public_path.read_text()
        if not public_key:
            raise ValueError("Public key file is empty")
        
        keys.append(_rsa_to_jwk(public_key, active_kid))

        # TODO: Support old/rotated keys when implementing key rotation
        # old = KEYS_DIR / "old"
        # if old.exists():
        #     for pem_file in old.glob("*.pem"):
        #         kid = pem_file.stem
        #         keys.append(_rsa_to_jwk(pem_file.read_text(), kid))

        return {"keys": keys}
    except Exception as e:
        logger.error(f"Failed to generate JWKS: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to retrieve JWKS"
        )