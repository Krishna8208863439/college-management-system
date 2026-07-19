"""Courses, Subjects, Departments, Batches endpoints."""
import uuid
from typing import Annotated
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role

router = APIRouter(prefix="/academic", tags=["Academic Structure"])


class DepartmentCreate(BaseModel):
    code: str
    name: str
    description: str | None = None


class CourseCreate(BaseModel):
    code: str
    name: str
    department_id: uuid.UUID
    duration_years: int = 4
    total_semesters: int = 8
    degree_type: str | None = None


class SubjectCreate(BaseModel):
    code: str
    name: str
    course_id: uuid.UUID
    semester: int
    credits: int = 3
    subject_type: str = "theory"
    is_elective: bool = False


class BatchCreate(BaseModel):
    name: str
    course_id: uuid.UUID
    academic_year_id: uuid.UUID
    section: str | None = None
    max_strength: int = 60


# ── Departments ──────────────────────────────────────────────────────────────

@router.post("/departments", status_code=201)
async def create_department(
    body: DepartmentCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_role("admin")),
):
    from app.services.academic_service import create_department
    return await create_department(db, body)


@router.get("/departments")
async def list_departments(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(get_current_user),
):
    from app.services.academic_service import list_departments
    return await list_departments(db)


# ── Courses ──────────────────────────────────────────────────────────────────

@router.post("/courses", status_code=201)
async def create_course(
    body: CourseCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_role("admin")),
):
    from app.services.academic_service import create_course
    return await create_course(db, body)


@router.get("/courses")
async def list_courses(
    db: Annotated[AsyncSession, Depends(get_db)],
    department_id: uuid.UUID | None = Query(default=None),
    current_user=Depends(get_current_user),
):
    from app.services.academic_service import list_courses
    return await list_courses(db, department_id)


# ── Subjects ─────────────────────────────────────────────────────────────────

@router.post("/subjects", status_code=201)
async def create_subject(
    body: SubjectCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_role("admin")),
):
    from app.services.academic_service import create_subject
    return await create_subject(db, body)


@router.get("/subjects")
async def list_subjects(
    db: Annotated[AsyncSession, Depends(get_db)],
    course_id: uuid.UUID | None = Query(default=None),
    semester: int | None = Query(default=None),
    current_user=Depends(get_current_user),
):
    from app.services.academic_service import list_subjects
    return await list_subjects(db, course_id, semester)


# ── Batches ──────────────────────────────────────────────────────────────────

@router.post("/batches", status_code=201)
async def create_batch(
    body: BatchCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_role("admin")),
):
    from app.services.academic_service import create_batch
    return await create_batch(db, body)


@router.get("/batches")
async def list_batches(
    db: Annotated[AsyncSession, Depends(get_db)],
    course_id: uuid.UUID | None = Query(default=None),
    current_user=Depends(get_current_user),
):
    from app.services.academic_service import list_batches
    return await list_batches(db, course_id)


# ── Timetable ────────────────────────────────────────────────────────────────

@router.get("/timetable/batch/{batch_id}")
async def get_batch_timetable(
    batch_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(get_current_user),
):
    from app.services.academic_service import get_timetable
    return await get_timetable(db, batch_id)
