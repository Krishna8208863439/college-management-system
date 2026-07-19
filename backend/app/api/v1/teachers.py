"""Teacher management endpoints."""
import uuid
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role

router = APIRouter(prefix="/teachers", tags=["Teachers"])


class TeacherCreate(BaseModel):
    email: EmailStr
    password: str
    employee_id: str
    full_name: str
    department_id: uuid.UUID
    designation: str | None = None
    qualification: str | None = None
    specialization: str | None = None
    experience_years: int = 0
    phone: str | None = None
    joining_date: str | None = None


@router.post("/", status_code=201)
async def create_teacher(
    body: TeacherCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_role("admin")),
):
    from app.services.teacher_service import create_teacher
    return await create_teacher(db, body)


@router.get("/")
async def list_teachers(
    db: Annotated[AsyncSession, Depends(get_db)],
    department_id: uuid.UUID | None = Query(default=None),
    search: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, le=100),
    current_user=Depends(require_role("admin")),
):
    from app.services.teacher_service import list_teachers
    return await list_teachers(db, department_id, search, page, limit)


@router.get("/{teacher_id}")
async def get_teacher(
    teacher_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(get_current_user),
):
    from app.services.teacher_service import get_teacher_by_id
    teacher = await get_teacher_by_id(db, teacher_id)
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found.")
    return teacher


@router.post("/{teacher_id}/subjects")
async def assign_subject(
    teacher_id: uuid.UUID,
    subject_id: uuid.UUID,
    batch_id: uuid.UUID | None = None,
    db: Annotated[AsyncSession, Depends(get_db)] = Depends(get_db),
    current_user=Depends(require_role("admin")),
):
    from app.services.teacher_service import assign_subject_to_teacher
    return await assign_subject_to_teacher(db, teacher_id, subject_id, batch_id)
