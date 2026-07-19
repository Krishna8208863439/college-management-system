"""Academic structure service: departments, courses, subjects, batches, timetable."""
import uuid
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.academic import (AcademicYear, Batch, Course, Department,
                                  Subject, TeacherSubject)


# ─── Departments ─────────────────────────────────────────────────────────────

async def create_department(db: AsyncSession, body) -> dict:
    dept = Department(code=body.code, name=body.name, description=getattr(body, "description", None))
    db.add(dept)
    await db.flush()
    return {"id": str(dept.id), "code": dept.code, "name": dept.name}


async def list_departments(db: AsyncSession) -> list:
    result = await db.execute(select(Department).where(Department.is_active == True))
    return [
        {"id": str(d.id), "code": d.code, "name": d.name, "description": d.description}
        for d in result.scalars().all()
    ]


# ─── Courses ──────────────────────────────────────────────────────────────────

async def create_course(db: AsyncSession, body) -> dict:
    course = Course(
        code=body.code,
        name=body.name,
        department_id=body.department_id,
        duration_years=body.duration_years,
        total_semesters=body.total_semesters,
        degree_type=getattr(body, "degree_type", None),
    )
    db.add(course)
    await db.flush()
    return {"id": str(course.id), "code": course.code, "name": course.name}


async def list_courses(db: AsyncSession, department_id: Optional[uuid.UUID]) -> list:
    query = select(Course).where(Course.is_active == True)
    if department_id:
        query = query.where(Course.department_id == department_id)
    result = await db.execute(query)
    return [
        {
            "id": str(c.id),
            "code": c.code,
            "name": c.name,
            "department_id": str(c.department_id),
            "duration_years": c.duration_years,
            "total_semesters": c.total_semesters,
            "degree_type": c.degree_type,
        }
        for c in result.scalars().all()
    ]


# ─── Subjects ─────────────────────────────────────────────────────────────────

async def create_subject(db: AsyncSession, body) -> dict:
    subject = Subject(
        code=body.code,
        name=body.name,
        course_id=body.course_id,
        semester=body.semester,
        credits=body.credits,
        subject_type=body.subject_type,
        is_elective=body.is_elective,
    )
    db.add(subject)
    await db.flush()
    return {"id": str(subject.id), "code": subject.code, "name": subject.name}


async def list_subjects(
    db: AsyncSession, course_id: Optional[uuid.UUID], semester: Optional[int]
) -> list:
    query = select(Subject)
    if course_id:
        query = query.where(Subject.course_id == course_id)
    if semester:
        query = query.where(Subject.semester == semester)
    result = await db.execute(query)
    return [
        {
            "id": str(s.id),
            "code": s.code,
            "name": s.name,
            "course_id": str(s.course_id),
            "semester": s.semester,
            "credits": s.credits,
            "subject_type": s.subject_type,
            "is_elective": s.is_elective,
        }
        for s in result.scalars().all()
    ]


# ─── Batches ──────────────────────────────────────────────────────────────────

async def create_batch(db: AsyncSession, body) -> dict:
    batch = Batch(
        name=body.name,
        course_id=body.course_id,
        academic_year_id=body.academic_year_id,
        section=getattr(body, "section", None),
        max_strength=body.max_strength,
    )
    db.add(batch)
    await db.flush()
    return {"id": str(batch.id), "name": batch.name}


async def list_batches(db: AsyncSession, course_id: Optional[uuid.UUID]) -> list:
    query = select(Batch)
    if course_id:
        query = query.where(Batch.course_id == course_id)
    result = await db.execute(query)
    return [
        {
            "id": str(b.id),
            "name": b.name,
            "course_id": str(b.course_id),
            "section": b.section,
            "current_semester": b.current_semester,
            "max_strength": b.max_strength,
        }
        for b in result.scalars().all()
    ]


# ─── Timetable ────────────────────────────────────────────────────────────────

async def get_timetable(db: AsyncSession, batch_id: uuid.UUID) -> dict:
    from app.models.academic import TeacherSubject
    from sqlalchemy.orm import selectinload

    # Get teacher-subject assignments for this batch
    result = await db.execute(
        select(TeacherSubject)
        .options(selectinload(TeacherSubject.subject), selectinload(TeacherSubject.teacher))
        .where(TeacherSubject.batch_id == batch_id)
    )
    assignments = result.scalars().all()

    # Build a mock weekly timetable from assignments
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    times = ["09:00", "10:00", "11:00", "14:00", "15:00"]
    slots = []
    for i, assignment in enumerate(assignments[:10]):
        slots.append({
            "day": days[i % 5],
            "start_time": times[i % 5],
            "end_time": f"{int(times[i % 5].split(':')[0]) + 1:02d}:00",
            "subject": assignment.subject.name if assignment.subject else "Unknown",
            "subject_code": assignment.subject.code if assignment.subject else "N/A",
            "teacher_id": str(assignment.teacher_id),
            "room": f"CS-{201 + i}",
        })

    return {"batch_id": str(batch_id), "slots": slots}
