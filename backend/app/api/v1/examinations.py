"""Examination and Results endpoints."""
import uuid
from typing import Annotated
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role, require_teacher_or_admin

router = APIRouter(prefix="/examinations", tags=["Examinations"])


class ExamCreate(BaseModel):
    name: str
    exam_type: str  # internal | midterm | final | quiz
    subject_id: uuid.UUID
    batch_id: uuid.UUID
    exam_date: str
    total_marks: float = 100
    passing_marks: float = 40
    venue: str | None = None


class MarksEntry(BaseModel):
    exam_id: uuid.UUID
    student_id: uuid.UUID
    marks_obtained: float | None = None
    is_absent: bool = False
    remarks: str | None = None


class BulkMarksEntry(BaseModel):
    exam_id: uuid.UUID
    entries: list[MarksEntry]


@router.post("/", status_code=201)
async def create_exam(
    body: ExamCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_teacher_or_admin),
):
    from app.services.exam_service import create_examination
    return await create_examination(db, body, current_user.id)


@router.get("/")
async def list_exams(
    db: Annotated[AsyncSession, Depends(get_db)],
    batch_id: uuid.UUID | None = Query(default=None),
    subject_id: uuid.UUID | None = Query(default=None),
    exam_type: str | None = Query(default=None),
    current_user=Depends(get_current_user),
):
    from app.services.exam_service import list_examinations
    return await list_examinations(db, batch_id, subject_id, exam_type)


@router.post("/marks")
async def enter_marks(
    body: BulkMarksEntry,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_teacher_or_admin),
):
    from app.services.exam_service import enter_bulk_marks
    return await enter_bulk_marks(db, body, current_user.id)


@router.get("/results/student/{student_id}")
async def get_student_results(
    student_id: uuid.UUID,
    semester: int | None = Query(default=None),
    db: Annotated[AsyncSession, Depends(get_db)] = Depends(get_db),
    current_user=Depends(get_current_user),
):
    from app.services.exam_service import get_student_results
    return await get_student_results(db, student_id, semester)


@router.post("/results/publish/{exam_id}")
async def publish_results(
    exam_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_teacher_or_admin),
):
    from app.services.exam_service import publish_exam_results
    return await publish_exam_results(db, exam_id)


@router.get("/results/student/{student_id}/report/pdf")
async def download_result_pdf(
    student_id: uuid.UUID,
    semester: int | None = Query(default=None),
    db: Annotated[AsyncSession, Depends(get_db)] = Depends(get_db),
    current_user=Depends(get_current_user),
):
    from fastapi.responses import StreamingResponse
    from app.services.report_service import generate_result_pdf
    pdf = await generate_result_pdf(db, student_id, semester)
    return StreamingResponse(
        pdf, media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=result_{student_id}.pdf"},
    )
