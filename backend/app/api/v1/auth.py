"""
Authentication endpoints: login, register, refresh, logout, OAuth.
"""
from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.core.security import (create_access_token, create_refresh_token,
                                hash_password, verify_password)

router = APIRouter(prefix="/auth", tags=["Authentication"])


# ─── Schemas ─────────────────────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    role: str = "student"
    full_name: str


class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    role: str
    user_id: str
    email: str


class RefreshRequest(BaseModel):
    refresh_token: str


class PasswordResetRequest(BaseModel):
    email: EmailStr


class PasswordResetConfirm(BaseModel):
    token: str
    new_password: str


# ─── Endpoints ────────────────────────────────────────────────────────────────

@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
    body: RegisterRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Register a new user. Admin must assign roles for teacher/student profiles."""
    from app.services.user_service import create_user, get_user_by_email

    existing = await get_user_by_email(db, body.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered.")

    user = await create_user(
        db=db,
        email=body.email,
        password=body.password,
        role=body.role,
    )
    return {"message": "Registration successful.", "user_id": str(user.id)}


@router.post("/login", response_model=LoginResponse)
async def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Annotated[AsyncSession, Depends(get_db)],
    request: Request,
):
    """OAuth2 password flow login. Returns JWT access + refresh tokens."""
    from app.services.user_service import get_user_by_email

    user = await get_user_by_email(db, form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is disabled. Contact admin.")

    access_token = create_access_token(subject=user.id, role=user.role)
    refresh_token = create_refresh_token(subject=user.id)

    # Persist refresh token hash
    from app.services.user_service import save_refresh_token
    await save_refresh_token(db, user_id=user.id, token=refresh_token)

    # Audit log
    from app.services.audit_service import log_action
    await log_action(
        db=db,
        user_id=user.id,
        action="LOGIN",
        resource="auth",
        ip_address=request.client.host if request.client else None,
    )

    return LoginResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        role=user.role,
        user_id=str(user.id),
        email=user.email,
    )


@router.post("/refresh", response_model=LoginResponse)
async def refresh_token(
    body: RefreshRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Exchange a valid refresh token for a new access token."""
    from app.core.security import decode_token
    from app.services.user_service import get_user_by_id, validate_refresh_token

    try:
        payload = decode_token(body.refresh_token)
        if payload.get("type") != "refresh":
            raise HTTPException(status_code=401, detail="Invalid token type.")
        user_id = payload["sub"]
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired refresh token.")

    user = await get_user_by_id(db, user_id)
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="User not found or inactive.")

    is_valid = await validate_refresh_token(db, user_id=user.id, token=body.refresh_token)
    if not is_valid:
        raise HTTPException(status_code=401, detail="Refresh token revoked or expired.")

    new_access = create_access_token(subject=user.id, role=user.role)
    new_refresh = create_refresh_token(subject=user.id)
    await validate_refresh_token(db, user_id=user.id, token=body.refresh_token)

    return LoginResponse(
        access_token=new_access,
        refresh_token=new_refresh,
        role=user.role,
        user_id=str(user.id),
        email=user.email,
    )


@router.post("/logout")
async def logout(
    current_user=Depends(get_current_user),
    db: Annotated[AsyncSession, Depends(get_db)] = Depends(get_db),
):
    """Invalidate all refresh tokens for the current user."""
    from app.services.user_service import revoke_all_refresh_tokens
    await revoke_all_refresh_tokens(db, user_id=current_user.id)
    return {"message": "Logged out successfully."}


@router.get("/me")
async def get_me(current_user=Depends(get_current_user)):
    """Return the current user's profile."""
    return {
        "id": str(current_user.id),
        "email": current_user.email,
        "role": current_user.role,
        "is_verified": current_user.is_verified,
        "avatar_url": current_user.avatar_url,
    }


@router.post("/forgot-password")
async def forgot_password(
    body: PasswordResetRequest,
    background_tasks: BackgroundTasks,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Initiate password reset flow via email OTP."""
    from app.services.user_service import get_user_by_email
    from app.services.email_service import send_password_reset_email

    user = await get_user_by_email(db, body.email)
    # Always return 200 to prevent email enumeration
    if user:
        background_tasks.add_task(send_password_reset_email, user.email, str(user.id))
    return {"message": "If that email exists, a reset link has been sent."}
