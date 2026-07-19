"""
Security utilities: JWT, password hashing, RBAC.
"""
from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import UUID

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings

# ─── Password Hashing ─────────────────────────────────────────────────────────

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=12)


def hash_password(password: str) -> str:
    """Hash a plaintext password using bcrypt."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plaintext password against its bcrypt hash."""
    return pwd_context.verify(plain_password, hashed_password)


# ─── JWT Tokens ───────────────────────────────────────────────────────────────

def create_access_token(subject: str | UUID, role: str, extra: dict[str, Any] | None = None) -> str:
    """Create a signed JWT access token."""
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload: dict[str, Any] = {
        "sub": str(subject),
        "role": role,
        "exp": expire,
        "iat": datetime.now(timezone.utc),
        "type": "access",
    }
    if extra:
        payload.update(extra)
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_refresh_token(subject: str | UUID) -> str:
    """Create a signed JWT refresh token."""
    expire = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    payload = {
        "sub": str(subject),
        "exp": expire,
        "iat": datetime.now(timezone.utc),
        "type": "refresh",
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_token(token: str) -> dict[str, Any]:
    """
    Decode and validate a JWT token.
    Raises JWTError if invalid or expired.
    """
    return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])


# ─── RBAC Role Definitions ────────────────────────────────────────────────────

ROLES = {
    "admin": {
        "level": 4,
        "permissions": ["*"],  # All permissions
    },
    "teacher": {
        "level": 3,
        "permissions": [
            "attendance:read", "attendance:write",
            "marks:read", "marks:write",
            "students:read",
            "assignments:read", "assignments:write",
            "reports:read",
            "predictions:read",
        ],
    },
    "student": {
        "level": 2,
        "permissions": [
            "own_data:read",
            "timetable:read",
            "results:read",
            "library:read",
            "chatbot:use",
            "placement:read", "placement:apply",
            "fee:read",
            "complaints:write",
        ],
    },
    "parent": {
        "level": 1,
        "permissions": [
            "child_data:read",
            "fee:read",
            "notifications:read",
        ],
    },
}


def has_permission(role: str, permission: str) -> bool:
    """Check if a role has a specific permission."""
    role_config = ROLES.get(role, {})
    perms = role_config.get("permissions", [])
    return "*" in perms or permission in perms
