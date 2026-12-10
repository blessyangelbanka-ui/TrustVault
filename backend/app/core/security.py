
import hashlib
import secrets

from pwdlib import PasswordHash


password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Securely hash a user's password."""
    return password_hasher.hash(password)


def verify_password(
    plain_password: str,
    stored_hash: str
) -> bool:
    """Verify a password against its stored hash."""
    return password_hasher.verify(
        plain_password,
        stored_hash
    )


def generate_session_token() -> str:
    """Generate a cryptographically secure session token."""
    return secrets.token_urlsafe(48)


def generate_csrf_token() -> str:
    """Generate a CSRF protection token."""
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    """Store only the SHA-256 hash of a session token."""
    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()
