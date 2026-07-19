"""Notices and Events endpoints."""
import uuid
from typing import Annotated
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role

router = APIRouter(prefix="/notices", tags=["Notices & Events"])


class NoticeCreate(BaseModel):
    title: str
    content: str
    category: str = "general"
    target_role: str = "all"
    is_pinned: bool = False


class EventCreate(BaseModel):
    title: str
    description: str | None = None
    event_date: str
    end_date: str | None = None
    venue: str | None = None
    event_type: str = "general"


@router.post("/", status_code=201)
async def create_notice(
    body: NoticeCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_role("admin", "teacher")),
):
    from app.services.notice_service import create_notice
    return await create_notice(db, body, current_user.id)


@router.get("/")
async def list_notices(
    db: Annotated[AsyncSession, Depends(get_db)],
    category: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20),
    current_user=Depends(get_current_user),
):
    from app.services.notice_service import list_notices
    return await list_notices(db, current_user.role, category, page, limit)


@router.post("/events", status_code=201)
async def create_event(
    body: EventCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_role("admin")),
):
    from app.services.notice_service import create_event
    return await create_event(db, body, current_user.id)


@router.get("/events")
async def list_events(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(get_current_user),
):
    from app.services.notice_service import list_events
    return await list_events(db)
