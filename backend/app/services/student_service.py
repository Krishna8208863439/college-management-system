"""Student CRUD service."""
import uuid
from typing import Optional

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.security import hash_password
from app.models.academic import Student
from app.models.user import User


async def create_student(db: AsyncSession, body) -> dict:
    """Create user + student profile atomically."""
    # Check email uniqueness
    existing = await db.execute(select(User).where(User.email == body.email))
    if existing.scalar_one_or_none():
        raise ValueError("Email already registered.")

    user = User(
        email=body.email,
        hashed_password=hash_password(body.password),
        role="student",
    )
    db.add(user)
    await db.flush()

    from datetime import date
    student = Student(
        user_id=user.id,
        roll_number=body.roll_number,
        department_id=body.department_id,
        course_id=body.course_id,
        batch_id=getattr(body, "batch_id", None),
        admission_date=date.today(),
        phone=getattr(body, "phone", None),
        guardian_name=getattr(body, "guardian_name", None),
        guardian_phone=getattr(body, "guardian_phone", None),
        guardian_email=getattr(body, "guardian_email", None),
        gender=getattr(body, "gender", None),
        category=getattr(body, "category", None),
    )
    db.add(student)
    await db.flush()
    return {"student_id": str(student.id), "user_id": str(user.id), "message": "Student created."}


async def list_students(
    db: AsyncSession,
    department_id: Optional[uuid.UUID],
    batch_id: Optional[uuid.UUID],
    search: Optional[str],
    page: int,
    limit: int,
) -> dict:
    query = select(Student).options(selectinload(Student.user))

    if department_id:
        query = query.where(Student.department_id == department_id)
    if batch_id:
        query = query.where(Student.batch_id == batch_id)
    if search:
        query = query.join(User, Student.user_id == User.id).where(
            or_(
                Student.roll_number.ilike(f"%{search}%"),
                User.email.ilike(f"%{search}%"),
            )
        )

    # Count
    count_result = await db.execute(select(func.count()).select_from(query.subquery()))
    total = count_result.scalar() or 0

    # Paginate
    query = query.offset((page - 1) * limit).limit(limit)
    result = await db.execute(query)
    students = result.scalars().all()

    items = [
        {
            "id": str(s.id),
            "user_id": str(s.user_id),
            "roll_number": s.roll_number,
            "email": s.user.email if s.user else None,
            "department_id": str(s.department_id) if s.department_id else None,
            "course_id": str(s.course_id) if s.course_id else None,
            "batch_id": str(s.batch_id) if s.batch_id else None,
            "current_semester": s.current_semester,
            "face_registered": s.face_registered,
            "phone": s.phone,
            "guardian_name": s.guardian_name,
        }
        for s in students
    ]

    return {
        "items": items,
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": (total + limit - 1) // limit,
    }


async def get_student_by_id(db: AsyncSession, student_id: uuid.UUID) -> Optional[dict]:
    result = await db.execute(
        select(Student)
        .options(selectinload(Student.user))
        .where(Student.id == student_id)
    )
    s = result.scalar_one_or_none()
    if not s:
        return None
    return {
        "id": str(s.id),
        "user_id": str(s.user_id),
        "roll_number": s.roll_number,
        "email": s.user.email if s.user else None,
        "department_id": str(s.department_id) if s.department_id else None,
        "course_id": str(s.course_id) if s.course_id else None,
        "batch_id": str(s.batch_id) if s.batch_id else None,
        "current_semester": s.current_semester,
        "face_registered": s.face_registered,
        "phone": s.phone,
        "gender": s.gender,
        "dob": str(s.dob) if s.dob else None,
        "guardian_name": s.guardian_name,
        "guardian_phone": s.guardian_phone,
        "guardian_email": s.guardian_email,
        "blood_group": s.blood_group,
        "category": s.category,
        "address": s.address,
        "admission_date": str(s.admission_date) if s.admission_date else None,
    }


async def update_student(db: AsyncSession, student_id: uuid.UUID, body) -> dict:
    result = await db.execute(select(Student).where(Student.id == student_id))
    s = result.scalar_one_or_none()
    if not s:
        raise ValueError("Student not found.")
    for field in ["phone", "address", "guardian_name", "guardian_phone"]:
        val = getattr(body, field, None)
        if val is not None:
            setattr(s, field, val)
    await db.flush()
    return {"message": "Student updated.", "student_id": str(student_id)}


async def delete_student(db: AsyncSession, student_id: uuid.UUID) -> None:
    result = await db.execute(
        select(Student).options(selectinload(Student.user)).where(Student.id == student_id)
    )
    s = result.scalar_one_or_none()
    if not s:
        raise ValueError("Student not found.")
    if s.user:
        await db.delete(s.user)  # Cascade deletes student via FK
    await db.flush()


async def update_student_avatar(
    db: AsyncSession, student_id: uuid.UUID, file_bytes: bytes, content_type: str
) -> str:
    """Save avatar file and update user.avatar_url."""
    import os, hashlib
    from app.core.config import settings

    os.makedirs(settings.UPLOAD_DIR + "/avatars", exist_ok=True)
    ext = content_type.split("/")[-1]
    filename = f"{hashlib.md5(str(student_id).encode()).hexdigest()}.{ext}"
    filepath = f"{settings.UPLOAD_DIR}/avatars/{filename}"

    with open(filepath, "wb") as f:
        f.write(file_bytes)

    url = f"/uploads/avatars/{filename}"

    result = await db.execute(select(Student).where(Student.id == student_id))
    s = result.scalar_one_or_none()
    if s and s.user:
        s.user.avatar_url = url

    await db.flush()
    return url
