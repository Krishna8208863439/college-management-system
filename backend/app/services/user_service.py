"""User service: CRUD operations on the users table."""
import hashlib
import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.models.user import RefreshToken, User


async def get_user_by_email(db: AsyncSession, email: str) -> User | None:
    result = await db.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()


async def get_user_by_id(db: AsyncSession, user_id: uuid.UUID | str) -> User | None:
    if isinstance(user_id, str):
        user_id = uuid.UUID(user_id)
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


async def create_user(
    db: AsyncSession, email: str, password: str, role: str
) -> User:
    user = User(
        email=email,
        hashed_password=hash_password(password),
        role=role,
    )
    db.add(user)
    await db.flush()
    return user


async def save_refresh_token(
    db: AsyncSession, user_id: uuid.UUID, token: str
) -> None:
    from datetime import timedelta
    from app.core.config import settings

    token_hash = hashlib.sha256(token.encode()).hexdigest()
    expires = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    rt = RefreshToken(user_id=user_id, token_hash=token_hash, expires_at=expires)
    db.add(rt)
    await db.flush()


async def validate_refresh_token(
    db: AsyncSession, user_id: uuid.UUID, token: str
) -> bool:
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    now = datetime.now(timezone.utc)
    result = await db.execute(
        select(RefreshToken).where(
            RefreshToken.user_id == user_id,
            RefreshToken.token_hash == token_hash,
            RefreshToken.expires_at > now,
        )
    )
    rt = result.scalar_one_or_none()
    if rt:
        await db.delete(rt)
        await db.flush()
        return True
    return False


async def revoke_all_refresh_tokens(db: AsyncSession, user_id: uuid.UUID) -> None:
    from sqlalchemy import delete
    await db.execute(delete(RefreshToken).where(RefreshToken.user_id == user_id))
    await db.flush()
