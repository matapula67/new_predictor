"""
utils/auth.py
=============
Handles password hashing, JWT token generation and verification.
All security logic is centralised here.
"""

import hashlib
import hmac
import os
import time
import base64
import json

# Secret key - in production, load from environment variable
SECRET_KEY = os.environ.get("SECRET_KEY", "diabetes_ai_secret_2026_change_in_production")


# ── PASSWORD HASHING ─────────────────────────────────────────

def hash_password(password: str) -> str:
    """Return a salted SHA-256 hash of the password."""
    salt = os.urandom(16).hex()
    hashed = hashlib.sha256((salt + password).encode()).hexdigest()
    return f"{salt}:{hashed}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Check a plaintext password against the stored salt:hash."""
    try:
        salt, hashed = stored_hash.split(":")
        return hmac.compare_digest(
            hashed,
            hashlib.sha256((salt + password).encode()).hexdigest()
        )
    except Exception:
        return False


# ── JWT TOKEN (simple implementation, no external library needed) ──

def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _b64url_decode(s: str) -> bytes:
    padding = 4 - len(s) % 4
    return base64.urlsafe_b64decode(s + "=" * padding)


def create_token(user_id: int, role: str, expires_in: int = 86400) -> str:
    """
    Create a simple JWT-like token.
    expires_in: seconds until expiry (default 24 hours)
    """
    header = _b64url_encode(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
    payload = _b64url_encode(json.dumps({
        "user_id": user_id,
        "role": role,
        "exp": int(time.time()) + expires_in
    }).encode())
    signature_input = f"{header}.{payload}".encode()
    signature = _b64url_encode(
        hmac.new(SECRET_KEY.encode(), signature_input, hashlib.sha256).digest()
    )
    return f"{header}.{payload}.{signature}"


def verify_token(token: str):
    """
    Verify the token. Returns payload dict if valid, else None.
    """
    try:
        header, payload, signature = token.split(".")
        expected_sig_input = f"{header}.{payload}".encode()
        expected_sig = _b64url_encode(
            hmac.new(SECRET_KEY.encode(), expected_sig_input, hashlib.sha256).digest()
        )
        if not hmac.compare_digest(signature, expected_sig):
            return None
        data = json.loads(_b64url_decode(payload))
        if data.get("exp", 0) < time.time():
            return None  # token expired
        return data
    except Exception:
        return None
