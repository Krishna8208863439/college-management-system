"""Student management endpoints."""
import uuid
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from pydantic import BaseModel, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role

router = APIRouter(prefix="/students", tags=["Students"])


class StudentCreate(BaseModel):
    email: EmailStr
    password: str
    roll_number: str
    full_name: str
    department_id: uuid.UUID
    course_id: uuid.UUID
    batch_id: uuid.UUID | None = None
    phone: str | None = None
    guardian_name: str | None = None
    guardian_phone: str | None = None
    guardian_email: str | None = None
    dob: str | None = None
    gender: str | None = None
    category: str | None = None


class StudentUpdate(BaseModel):
    phone: str | None = None
    address: str | None = None
    guardian_name: str | None = None
    guardian_phone: str | None = None


@router.post("/", status_code=201)
async def create_student(
    body: StudentCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_role("admin")),
):
    """Admin: Register a new student."""
    from app.services.student_service import create_student
    return await create_student(db, body)


@router.get("/")
async def list_students(
    db: Annotated[AsyncSession, Depends(get_db)],
    department_id: uuid.UUID | None = Query(default=None),
    batch_id: uuid.UUID | None = Query(default=None),
    search: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, le=100),
    current_user=Depends(require_role("admin", "teacher")),
):
    """List students with filtering and pagination."""
    from app.services.student_service import list_students
    return await list_students(db, department_id, batch_id, search, page, limit)


@router.get("/{student_id}")
async def get_student(
    student_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(get_current_user),
):
    """Get a single student's full profile."""
    from app.services.student_service import get_student_by_id
    student = await get_student_by_id(db, student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found.")
    return student


@router.patch("/{student_id}")
async def update_student(
    student_id: uuid.UUID,
    body: StudentUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(get_current_user),
):
    """Update student profile."""
    from app.services.student_service import update_student
    return await update_student(db, student_id, body)


@router.delete("/{student_id}")
async def delete_student(
    student_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_role("admin")),
):
    """Admin: Delete a student."""
    from app.services.student_service import delete_student
    await delete_student(db, student_id)
    return {"message": "Student deleted."}


@router.post("/{student_id}/avatar")
async def upload_avatar(
    student_id: uuid.UUID,
    file: UploadFile = File(...),
    db: Annotated[AsyncSession, Depends(get_db)] = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Upload student profile photo."""
    from app.services.student_service import update_student_avatar
    url = await update_student_avatar(db, student_id, await file.read(), file.content_type)
    return {"avatar_url": url}


@router.post("/scan-document")
async def scan_student_document(
    file: UploadFile = File(...),
    current_user=Depends(require_role("admin")),
):
    """Admin: Scan a student admission document using OCR."""
    from app.ai.ocr.document_scanner import document_scanner
    content = await file.read()
    if file.content_type == "application/pdf":
        text = document_scanner.extract_from_pdf(content)
        data = document_scanner._parse_student_fields(text)
    else:
        data = document_scanner.extract_student_data(content)
    return data

