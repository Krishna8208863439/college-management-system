"""Teacher CRUD service."""
import uuid
from typing import Optional

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.security import hash_password
from app.models.academic import Teacher, TeacherSubject
from app.models.user import User


async def create_teacher(db: AsyncSession, body) -> dict:
    existing = await db.execute(select(User).where(User.email == body.email))
    if existing.scalar_one_or_none():
        raise ValueError("Email already registered.")

    user = User(
        email=body.email,
        hashed_password=hash_password(body.password),
        role="teacher",
    )
    db.add(user)
    await db.flush()

    from datetime import date
    teacher = Teacher(
        user_id=user.id,
        employee_id=body.employee_id,
        department_id=body.department_id,
        designation=getattr(body, "designation", None),
        qualification=getattr(body, "qualification", None),
        specialization=getattr(body, "specialization", None),
        experience_years=getattr(body, "experience_years", 0),
        phone=getattr(body, "phone", None),
    )
    db.add(teacher)
    await db.flush()
    return {"teacher_id": str(teacher.id), "user_id": str(user.id), "message": "Teacher created."}


async def list_teachers(
    db: AsyncSession,
    department_id: Optional[uuid.UUID],
    search: Optional[str],
    page: int,
    limit: int,
) -> dict:
    query = select(Teacher).options(selectinload(Teacher.user))
    if department_id:
        query = query.where(Teacher.department_id == department_id)
    if search:
        query = query.join(User, Teacher.user_id == User.id).where(
            User.email.ilike(f"%{search}%")
        )

    count_result = await db.execute(select(func.count()).select_from(query.subquery()))
    total = count_result.scalar() or 0

    query = query.offset((page - 1) * limit).limit(limit)
    result = await db.execute(query)
    teachers = result.scalars().all()

    items = [
        {
            "id": str(t.id),
            "user_id": str(t.user_id),
            "employee_id": t.employee_id,
            "email": t.user.email if t.user else None,
            "department_id": str(t.department_id) if t.department_id else None,
            "designation": t.designation,
            "qualification": t.qualification,
            "experience_years": t.experience_years,
            "phone": t.phone,
        }
        for t in teachers
    ]
    return {"items": items, "total": total, "page": page, "limit": limit}


async def get_teacher_by_id(db: AsyncSession, teacher_id: uuid.UUID) -> Optional[dict]:
    result = await db.execute(
        select(Teacher).options(selectinload(Teacher.user)).where(Teacher.id == teacher_id)
    )
    t = result.scalar_one_or_none()
    if not t:
        return None
    return {
        "id": str(t.id),
        "employee_id": t.employee_id,
        "email": t.user.email if t.user else None,
        "department_id": str(t.department_id) if t.department_id else None,
        "designation": t.designation,
        "qualification": t.qualification,
        "specialization": t.specialization,
        "experience_years": t.experience_years,
        "phone": t.phone,
        "joining_date": str(t.joining_date) if t.joining_date else None,
    }


async def assign_subject_to_teacher(
    db: AsyncSession,
    teacher_id: uuid.UUID,
    subject_id: uuid.UUID,
    batch_id: Optional[uuid.UUID],
) -> dict:
    assignment = TeacherSubject(
        teacher_id=teacher_id,
        subject_id=subject_id,
        batch_id=batch_id,
    )
    db.add(assignment)
    await db.flush()
    return {"message": "Subject assigned to teacher.", "assignment_id": str(assignment.id)}
