"""Complaints and Feedback endpoints."""
import uuid
from typing import Annotated
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role

router = APIRouter(prefix="/complaints", tags=["Complaints & Feedback"])


class ComplaintCreate(BaseModel):
    category: str
    subject: str
    description: str
    priority: str = "medium"


class ComplaintResolve(BaseModel):
    resolution: str
    status: str = "resolved"


class FeedbackCreate(BaseModel):
    target_type: str  # teacher | course | facility
    target_id: uuid.UUID | None = None
    rating: int
    comment: str | None = None
    is_anonymous: bool = False


@router.post("/", status_code=201)
async def submit_complaint(
    body: ComplaintCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(get_current_user),
):
    from app.services.complaint_service import create_complaint
    return await create_complaint(db, body, current_user.id)


@router.get("/")
async def list_complaints(
    db: Annotated[AsyncSession, Depends(get_db)],
    status: str | None = Query(default=None),
    category: str | None = Query(default=None),
    current_user=Depends(require_role("admin")),
):
    from app.services.complaint_service import list_complaints
    return await list_complaints(db, status, category)


@router.get("/my")
async def my_complaints(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(get_current_user),
):
    from app.services.complaint_service import get_user_complaints
    return await get_user_complaints(db, current_user.id)


@router.patch("/{complaint_id}/resolve")
async def resolve_complaint(
    complaint_id: uuid.UUID,
    body: ComplaintResolve,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_role("admin")),
):
    from app.services.complaint_service import resolve_complaint
    return await resolve_complaint(db, complaint_id, body, current_user.id)


@router.post("/feedback", status_code=201)
async def submit_feedback(
    body: FeedbackCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(get_current_user),
):
    from app.services.complaint_service import create_feedback
    return await create_feedback(db, body, current_user.id)
