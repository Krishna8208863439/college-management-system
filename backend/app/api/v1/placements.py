"""Placement management endpoints."""
import uuid
from typing import Annotated
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role

router = APIRouter(prefix="/placements", tags=["Placements"])


class DriveCreate(BaseModel):
    company_name: str
    job_role: str
    job_description: str | None = None
    package_lpa: float | None = None
    min_cgpa: float = 6.0
    eligible_departments: list[str] = []
    application_deadline: str | None = None
    drive_date: str | None = None
    venue: str | None = None
    process_details: str | None = None


@router.post("/drives", status_code=201)
async def create_drive(
    body: DriveCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_role("admin")),
):
    from app.services.placement_service import create_drive
    return await create_drive(db, body)


@router.get("/drives")
async def list_drives(
    db: Annotated[AsyncSession, Depends(get_db)],
    status: str | None = Query(default=None),
    current_user=Depends(get_current_user),
):
    from app.services.placement_service import list_drives
    return await list_drives(db, status)


@router.post("/drives/{drive_id}/apply")
async def apply_for_drive(
    drive_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_role("student")),
):
    from app.services.placement_service import apply_to_drive
    student_id = current_user.student_profile.id if current_user.student_profile else None
    return await apply_to_drive(db, drive_id, student_id)


@router.get("/drives/{drive_id}/applicants")
async def get_applicants(
    drive_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_role("admin")),
):
    from app.services.placement_service import get_drive_applicants
    return await get_drive_applicants(db, drive_id)


@router.get("/analytics")
async def placement_analytics(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_role("admin")),
):
    from app.services.placement_service import get_placement_analytics
    return await get_placement_analytics(db)
