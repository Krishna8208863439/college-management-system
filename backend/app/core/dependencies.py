"""
FastAPI dependency injection functions for auth and role checking.
"""
from typing import Annotated
from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import decode_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    """
    Decode JWT and return the current authenticated user dict.
    Raises 401 if token is invalid or expired.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = decode_token(token)
        user_id: str = payload.get("sub")
        role: str = payload.get("role")
        token_type: str = payload.get("type")
        if not user_id or not role or token_type != "access":
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    # Lazy import to avoid circular deps
    from app.services.user_service import get_user_by_id

    user = await get_user_by_id(db, UUID(user_id))
    if user is None or not user.is_active:
        raise credentials_exception
    return user


def require_role(*roles: str):
    """
    Dependency factory that ensures the current user has one of the given roles.

    Usage:
        @router.get("/admin-only")
        async def admin_view(user = Depends(require_role("admin"))):
            ...
    """
    async def _check_role(current_user=Depends(get_current_user)):
        if current_user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access requires one of roles: {', '.join(roles)}",
            )
        return current_user

    return _check_role


# Convenience aliases
require_admin = require_role("admin")
require_teacher_or_admin = require_role("teacher", "admin")
require_student = require_role("student")
require_parent = require_role("parent")
