import base64
import hashlib
import hmac
import os
from typing import Tuple

try:
    import bcrypt  # type: ignore
except Exception:  # pragma: no cover - optional dependency
    bcrypt = None  # type: ignore


PBKDF2_PREFIX = "pbkdf2$sha256"
PBKDF2_ITERATIONS = 260_000
PBKDF2_SALT_BYTES = 16
PBKDF2_KEY_LEN = 32


def _b64encode(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).decode("ascii").rstrip("=")


def _b64decode(s: str) -> bytes:
    # Restore padding for urlsafe_b64
    pad = "=" * (-len(s) % 4)
    return base64.urlsafe_b64decode(s + pad)


def _hash_password_pbkdf2(password: str) -> str:
    salt = os.urandom(PBKDF2_SALT_BYTES)
    dk = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS, dklen=PBKDF2_KEY_LEN
    )
    return f"{PBKDF2_PREFIX}${PBKDF2_ITERATIONS}${_b64encode(salt)}${_b64encode(dk)}"


def _verify_password_pbkdf2(password: str, encoded: str) -> bool:
    try:
        parts = encoded.split("$")
        if len(parts) != 5:
            return False
        scheme, algo, iter_s, salt_b64, dk_b64 = parts
        if scheme != "pbkdf2" or algo != "sha256":
            return False
        iterations = int(iter_s)
        salt = _b64decode(salt_b64)
        expected = _b64decode(dk_b64)
        calculated = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), salt, iterations, dklen=len(expected)
        )
        return hmac.compare_digest(calculated, expected)
    except Exception:
        return False


def hash_password(password: str) -> str:
    """Hash password using bcrypt if available, otherwise PBKDF2-HMAC-SHA256.

    - If bcrypt is present, returns the standard bcrypt string (e.g. "$2b$...")
    - Otherwise, returns a PBKDF2 string in the form:
      "pbkdf2$sha256$<iterations>$<salt_b64>$<hash_b64>"
    """
    if bcrypt is not None:
        salt = bcrypt.gensalt(rounds=12)
        return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")
    return _hash_password_pbkdf2(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Verify password against stored hash.

    Supports both bcrypt (if installed) and PBKDF2 hashes produced by this module.
    - Bcrypt hashes typically start with "$2". If bcrypt is not installed, returns False
      for such hashes.
    - PBKDF2 hashes start with "pbkdf2$sha256$" and are always supported.
    """
    if password_hash.startswith("$2"):
        if bcrypt is None:
            return False
        try:
            return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
        except Exception:
            return False

    if password_hash.startswith(PBKDF2_PREFIX + "$"):
        return _verify_password_pbkdf2(password, password_hash)

    # Unknown format; do not match for safety
    return False
