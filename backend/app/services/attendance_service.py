"""
Attendance service — session management, batch marking, analytics.
"""
import uuid
from datetime import date
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.attendance import AttendanceRecord, AttendanceSession
from app.models.academic import Student, Subject


async def create_attendance_session(
    db: AsyncSession,
    teacher_id: Optional[uuid.UUID],
    subject_id: uuid.UUID,
    batch_id: uuid.UUID,
    session_date: date,
    session_type: str = "manual",
) -> AttendanceSession:
    session = AttendanceSession(
        subject_id=subject_id,
        teacher_id=teacher_id,
        batch_id=batch_id,
        session_date=session_date,
        session_type=session_type,
    )
    db.add(session)
    await db.flush()
    return session


async def mark_attendance_batch(
    db: AsyncSession,
    session_id: uuid.UUID,
    records: list[dict],
) -> dict:
    """
    Bulk mark attendance.
    records: [{"student_id": "...", "status": "present|absent|late|excused"}]
    """
    # Fetch existing records to avoid duplicates
    result = await db.execute(
        select(AttendanceRecord.student_id).where(
            AttendanceRecord.session_id == session_id
        )
    )
    already_marked = {str(r) for r in result.scalars().all()}

    added = 0
    updated = 0
    for rec in records:
        sid = str(rec.get("student_id", ""))
        status = rec.get("status", "present")
        if sid in already_marked:
            # Update existing record
            existing = await db.execute(
                select(AttendanceRecord).where(
                    AttendanceRecord.session_id == session_id,
                    AttendanceRecord.student_id == uuid.UUID(sid),
                )
            )
            ar = existing.scalar_one_or_none()
            if ar:
                ar.status = status
                updated += 1
        else:
            ar = AttendanceRecord(
                session_id=session_id,
                student_id=uuid.UUID(sid),
                status=status,
                marked_by="manual",
            )
            db.add(ar)
            added += 1

    # Update session summary
    session_result = await db.execute(
        select(AttendanceSession).where(AttendanceSession.id == session_id)
    )
    session = session_result.scalar_one_or_none()
    if session:
        present_count = await db.execute(
            select(func.count(AttendanceRecord.id)).where(
                AttendanceRecord.session_id == session_id,
                AttendanceRecord.status.in_(["present", "late"]),
            )
        )
        absent_count = await db.execute(
            select(func.count(AttendanceRecord.id)).where(
                AttendanceRecord.session_id == session_id,
                AttendanceRecord.status == "absent",
            )
        )
        session.total_present = present_count.scalar() or 0
        session.total_absent = absent_count.scalar() or 0

    await db.flush()
    return {"added": added, "updated": updated, "session_id": str(session_id)}


async def get_session_records(db: AsyncSession, session_id: uuid.UUID) -> dict:
    """Get all attendance records for a session with student details."""
    result = await db.execute(
        select(AttendanceRecord, Student)
        .join(Student, AttendanceRecord.student_id == Student.id)
        .where(AttendanceRecord.session_id == session_id)
        .order_by(Student.roll_number)
    )
    rows = result.fetchall()

    records = []
    for record, student in rows:
        records.append({
            "record_id": str(record.id),
            "student_id": str(student.id),
            "roll_number": student.roll_number,
            "status": record.status,
            "marked_by": record.marked_by,
            "confidence": record.confidence,
            "marked_at": record.marked_at.isoformat() if record.marked_at else None,
        })

    return {"session_id": str(session_id), "records": records, "total": len(records)}


async def get_student_attendance_summary(
    db: AsyncSession,
    student_id: uuid.UUID,
    subject_id: Optional[uuid.UUID] = None,
) -> dict:
    """Calculate attendance summary for a student."""
    base_query = select(AttendanceRecord).where(
        AttendanceRecord.student_id == student_id
    )

    if subject_id:
        # Filter by subject via session join
        sessions_result = await db.execute(
            select(AttendanceSession.id).where(
                AttendanceSession.subject_id == subject_id
            )
        )
        session_ids = [r for r in sessions_result.scalars().all()]
        base_query = base_query.where(AttendanceRecord.session_id.in_(session_ids))

    total_result = await db.execute(
        select(func.count(AttendanceRecord.id)).where(
            AttendanceRecord.student_id == student_id,
            *(
                [AttendanceRecord.session_id.in_(session_ids)]
                if subject_id else []
            )
        )
    )
    total = total_result.scalar() or 0

    present_result = await db.execute(
        select(func.count(AttendanceRecord.id)).where(
            AttendanceRecord.student_id == student_id,
            AttendanceRecord.status.in_(["present", "late"]),
        )
    )
    present = present_result.scalar() or 0

    percentage = round((present / total * 100), 2) if total > 0 else 0.0

    return {
        "student_id": str(student_id),
        "subject_id": str(subject_id) if subject_id else None,
        "total_classes": total,
        "total_present": present,
        "total_absent": total - present,
        "percentage": percentage,
        "is_eligible": percentage >= 75,
    }


async def get_batch_attendance_report(
    db: AsyncSession,
    batch_id: uuid.UUID,
    subject_id: Optional[uuid.UUID] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
) -> dict:
    """Generate a full attendance report for a batch."""
    # Get all students in the batch
    student_result = await db.execute(
        select(Student).where(Student.batch_id == batch_id)
    )
    students = student_result.scalars().all()

    # Build sessions query
    sessions_query = select(AttendanceSession).where(
        AttendanceSession.batch_id == batch_id
    )
    if subject_id:
        sessions_query = sessions_query.where(
            AttendanceSession.subject_id == subject_id
        )
    if start_date:
        sessions_query = sessions_query.where(
            AttendanceSession.session_date >= start_date
        )
    if end_date:
        sessions_query = sessions_query.where(
            AttendanceSession.session_date <= end_date
        )
    sessions_result = await db.execute(sessions_query)
    sessions = sessions_result.scalars().all()
    session_ids = [s.id for s in sessions]

    report = []
    for student in students:
        if not session_ids:
            report.append({
                "student_id": str(student.id),
                "roll_number": student.roll_number,
                "total_classes": 0,
                "present": 0,
                "absent": 0,
                "percentage": 0.0,
            })
            continue

        present_q = await db.execute(
            select(func.count(AttendanceRecord.id)).where(
                AttendanceRecord.student_id == student.id,
                AttendanceRecord.session_id.in_(session_ids),
                AttendanceRecord.status.in_(["present", "late"]),
            )
        )
        present = present_q.scalar() or 0
        total = len(session_ids)
        pct = round(present / total * 100, 2) if total else 0

        report.append({
            "student_id": str(student.id),
            "roll_number": student.roll_number,
            "total_classes": total,
            "present": present,
            "absent": total - present,
            "percentage": pct,
            "is_eligible": pct >= 75,
        })

    report.sort(key=lambda x: x["percentage"])

    return {
        "batch_id": str(batch_id),
        "total_sessions": len(sessions),
        "total_students": len(students),
        "students": report,
    }
