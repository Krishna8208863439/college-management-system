"""Examination and results service."""
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.attendance import AttendanceSession


class ExaminationModel:
    pass


async def create_examination(db: AsyncSession, body, created_by: uuid.UUID) -> dict:
    from sqlalchemy import text
    # Using raw insert since we have the model defined in schema but not imported here
    result = await db.execute(
        text("""
            INSERT INTO examinations
                (name, exam_type, subject_id, batch_id, exam_date, total_marks, passing_marks, venue)
            VALUES
                (:name, :exam_type, :subject_id, :batch_id, :exam_date, :total_marks, :passing_marks, :venue)
            RETURNING id
        """),
        {
            "name": body.name,
            "exam_type": body.exam_type,
            "subject_id": str(body.subject_id),
            "batch_id": str(body.batch_id),
            "exam_date": body.exam_date,
            "total_marks": body.total_marks,
            "passing_marks": body.passing_marks,
            "venue": getattr(body, "venue", None),
        }
    )
    exam_id = result.scalar()
    await db.flush()
    return {"exam_id": str(exam_id), "message": "Examination created."}


async def list_examinations(
    db: AsyncSession,
    batch_id: Optional[uuid.UUID],
    subject_id: Optional[uuid.UUID],
    exam_type: Optional[str],
) -> list:
    from sqlalchemy import text
    conditions = []
    params: dict = {}
    if batch_id:
        conditions.append("batch_id = :batch_id")
        params["batch_id"] = str(batch_id)
    if subject_id:
        conditions.append("subject_id = :subject_id")
        params["subject_id"] = str(subject_id)
    if exam_type:
        conditions.append("exam_type = :exam_type")
        params["exam_type"] = exam_type

    where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
    result = await db.execute(
        text(f"SELECT id, name, exam_type, exam_date, total_marks, passing_marks, venue FROM examinations {where} ORDER BY exam_date DESC"),
        params
    )
    rows = result.fetchall()
    return [
        {
            "id": str(r[0]),
            "name": r[1],
            "exam_type": r[2],
            "exam_date": str(r[3]),
            "total_marks": r[4],
            "passing_marks": r[5],
            "venue": r[6],
        }
        for r in rows
    ]


async def enter_bulk_marks(db: AsyncSession, body, entered_by: uuid.UUID) -> dict:
    from sqlalchemy import text
    inserted = 0
    for entry in body.entries:
        grade = _calculate_grade(entry.marks_obtained or 0, 100)
        await db.execute(
            text("""
                INSERT INTO exam_results (exam_id, student_id, marks_obtained, grade, is_absent, entered_by)
                VALUES (:exam_id, :student_id, :marks, :grade, :absent, :by)
                ON CONFLICT (exam_id, student_id) DO UPDATE
                SET marks_obtained = EXCLUDED.marks_obtained,
                    grade = EXCLUDED.grade,
                    is_absent = EXCLUDED.is_absent
            """),
            {
                "exam_id": str(entry.exam_id),
                "student_id": str(entry.student_id),
                "marks": entry.marks_obtained,
                "grade": grade,
                "absent": entry.is_absent,
                "by": str(entered_by),
            }
        )
        inserted += 1
    await db.flush()
    return {"inserted": inserted, "message": "Marks saved."}


async def get_student_results(
    db: AsyncSession, student_id: uuid.UUID, semester: Optional[int]
) -> list:
    from sqlalchemy import text
    params = {"student_id": str(student_id)}
    semester_filter = ""
    if semester:
        semester_filter = "AND e.semester_filter = :semester"
        params["semester"] = semester

    result = await db.execute(
        text(f"""
            SELECT er.id, er.exam_id, er.marks_obtained, er.grade,
                   er.is_absent, er.is_published, ex.name, ex.exam_type, ex.total_marks
            FROM exam_results er
            JOIN examinations ex ON er.exam_id = ex.id
            WHERE er.student_id = :student_id
            ORDER BY ex.exam_date DESC
        """),
        params
    )
    rows = result.fetchall()
    return [
        {
            "id": str(r[0]),
            "exam_id": str(r[1]),
            "marks_obtained": r[2],
            "grade": r[3],
            "is_absent": r[4],
            "is_published": r[5],
            "exam_name": r[6],
            "exam_type": r[7],
            "total_marks": r[8],
        }
        for r in rows
    ]


async def publish_exam_results(db: AsyncSession, exam_id: uuid.UUID) -> dict:
    from sqlalchemy import text
    await db.execute(
        text("UPDATE exam_results SET is_published = TRUE WHERE exam_id = :exam_id"),
        {"exam_id": str(exam_id)}
    )
    await db.flush()
    return {"message": "Results published.", "exam_id": str(exam_id)}


def _calculate_grade(marks: float, total: float) -> str:
    pct = (marks / total) * 100 if total > 0 else 0
    if pct >= 90: return "A+"
    if pct >= 80: return "A"
    if pct >= 70: return "B"
    if pct >= 60: return "C"
    if pct >= 50: return "D"
    if pct >= 40: return "E"
    return "F"
