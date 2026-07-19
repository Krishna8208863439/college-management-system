"""Dashboard aggregation service."""
import uuid
from typing import Optional

from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession


async def get_admin_dashboard(db: AsyncSession) -> dict:
    """Aggregate all admin dashboard stats."""
    # Total counts
    students_count = await db.execute(text("SELECT COUNT(*) FROM students"))
    teachers_count = await db.execute(text("SELECT COUNT(*) FROM teachers"))
    depts_count = await db.execute(text("SELECT COUNT(*) FROM departments WHERE is_active = TRUE"))
    courses_count = await db.execute(text("SELECT COUNT(*) FROM courses WHERE is_active = TRUE"))

    # Today's attendance %
    today_att = await db.execute(text("""
        SELECT
            ROUND(
                COUNT(*) FILTER (WHERE ar.status IN ('present','late'))::numeric /
                NULLIF(COUNT(*), 0) * 100,
                1
            ) as pct
        FROM attendance_records ar
        JOIN attendance_sessions s ON ar.session_id = s.id
        WHERE s.session_date = CURRENT_DATE
    """))

    # Fee collection this month
    fee_collected = await db.execute(text("""
        SELECT COALESCE(SUM(amount), 0)
        FROM fee_transactions
        WHERE DATE_TRUNC('month', payment_date) = DATE_TRUNC('month', CURRENT_DATE)
        AND status = 'success'
    """))

    # Pending complaints
    complaints = await db.execute(text(
        "SELECT COUNT(*) FROM complaints WHERE status IN ('open', 'in_progress')"
    ))

    # AI risk distribution
    risk_dist = await db.execute(text("""
        SELECT risk_level, COUNT(*) FROM ai_predictions
        GROUP BY risk_level
    """))
    risk_rows = risk_dist.fetchall()
    risk_map = {r[0]: r[1] for r in risk_rows if r[0]}

    # Department stats
    dept_stats = await db.execute(text("""
        SELECT d.name, COUNT(s.id) as student_count
        FROM departments d
        LEFT JOIN students s ON s.department_id = d.id
        WHERE d.is_active = TRUE
        GROUP BY d.id, d.name
        ORDER BY student_count DESC
    """))

    # Attendance trend (last 7 days)
    att_trend = await db.execute(text("""
        SELECT
            s.session_date,
            ROUND(
                COUNT(*) FILTER (WHERE ar.status IN ('present','late'))::numeric /
                NULLIF(COUNT(*), 0) * 100,
                1
            ) as pct
        FROM attendance_sessions s
        LEFT JOIN attendance_records ar ON ar.session_id = s.id
        WHERE s.session_date >= CURRENT_DATE - INTERVAL '7 days'
        GROUP BY s.session_date
        ORDER BY s.session_date
    """))

    return {
        "total_students": students_count.scalar() or 0,
        "total_teachers": teachers_count.scalar() or 0,
        "total_departments": depts_count.scalar() or 0,
        "total_courses": courses_count.scalar() or 0,
        "today_attendance_pct": float(today_att.scalar() or 0),
        "monthly_fee_collection": float(fee_collected.scalar() or 0),
        "pending_complaints": complaints.scalar() or 0,
        "risk_distribution": {
            "low": risk_map.get("low", 0),
            "medium": risk_map.get("medium", 0),
            "high": risk_map.get("high", 0),
        },
        "department_stats": [
            {"name": r[0], "students": r[1]} for r in dept_stats.fetchall()
        ],
        "attendance_trend": [
            {"date": str(r[0]), "percentage": float(r[1] or 0)}
            for r in att_trend.fetchall()
        ],
    }


async def get_teacher_dashboard(db: AsyncSession, teacher_id: Optional[uuid.UUID]) -> dict:
    """Teacher-specific dashboard data."""
    if not teacher_id:
        return _empty_teacher_dashboard()

    # Count students in assigned batches
    student_count = await db.execute(text("""
        SELECT COUNT(DISTINCT s.id)
        FROM students s
        JOIN batches b ON s.batch_id = b.id
        WHERE b.id IN (
            SELECT DISTINCT batch_id FROM teacher_subjects WHERE teacher_id = :tid
        )
    """), {"tid": str(teacher_id)})

    # Today's sessions
    today_sessions = await db.execute(text("""
        SELECT COUNT(*) FROM attendance_sessions
        WHERE teacher_id = :tid AND session_date = CURRENT_DATE
    """), {"tid": str(teacher_id)})

    # Average attendance for teacher's sessions
    avg_att = await db.execute(text("""
        SELECT ROUND(AVG(
            CASE WHEN (total_present + total_absent) > 0
            THEN total_present::numeric / (total_present + total_absent) * 100
            ELSE 0 END
        ), 1)
        FROM attendance_sessions WHERE teacher_id = :tid
    """), {"tid": str(teacher_id)})

    # High risk students
    high_risk = await db.execute(text("""
        SELECT COUNT(*) FROM ai_predictions ap
        JOIN students s ON ap.student_id = s.id
        JOIN batches b ON s.batch_id = b.id
        WHERE ap.risk_level = 'high'
        AND b.id IN (SELECT DISTINCT batch_id FROM teacher_subjects WHERE teacher_id = :tid)
    """), {"tid": str(teacher_id)})

    # Upcoming exams
    upcoming = await db.execute(text("""
        SELECT name, exam_date, exam_type FROM examinations
        WHERE exam_date >= CURRENT_DATE
        AND batch_id IN (SELECT DISTINCT batch_id FROM teacher_subjects WHERE teacher_id = :tid)
        ORDER BY exam_date ASC LIMIT 5
    """), {"tid": str(teacher_id)})

    return {
        "total_students": student_count.scalar() or 0,
        "today_sessions": today_sessions.scalar() or 0,
        "avg_attendance": float(avg_att.scalar() or 0),
        "high_risk_students": high_risk.scalar() or 0,
        "upcoming_exams": [
            {"name": r[0], "date": str(r[1]), "type": r[2]}
            for r in upcoming.fetchall()
        ],
    }


async def get_student_dashboard(db: AsyncSession, student_id: Optional[uuid.UUID]) -> dict:
    """Student-specific dashboard data."""
    if not student_id:
        return _empty_student_dashboard()

    from app.services.attendance_service import get_student_attendance_summary
    att = await get_student_attendance_summary(db, student_id)

    # Latest AI prediction
    pred_result = await db.execute(text("""
        SELECT predicted_grade, risk_level, failure_probability, predicted_sgpa, suggestions
        FROM ai_predictions WHERE student_id = :sid
        ORDER BY predicted_at DESC LIMIT 1
    """), {"sid": str(student_id)})
    pred_row = pred_result.fetchone()

    # Fee status
    fee_result = await db.execute(text("""
        SELECT status, amount_due, due_date FROM fee_invoices
        WHERE student_id = :sid ORDER BY due_date DESC LIMIT 1
    """), {"sid": str(student_id)})
    fee_row = fee_result.fetchone()

    return {
        "overall_attendance_pct": att["percentage"],
        "attendance_summary": [att],
        "ai_prediction": {
            "predicted_grade": pred_row[0] if pred_row else None,
            "risk_level": pred_row[1] if pred_row else "low",
            "failure_probability": float(pred_row[2]) if pred_row and pred_row[2] else 0,
            "predicted_sgpa": float(pred_row[3]) if pred_row and pred_row[3] else 0,
            "suggestions": pred_row[4] if pred_row and pred_row[4] else [],
        } if pred_row else None,
        "fee_status": {
            "status": fee_row[0],
            "amount_due": float(fee_row[1] or 0),
            "due_date": str(fee_row[2]),
        } if fee_row else None,
        "today_timetable": [],
        "notifications": [],
    }


async def get_parent_dashboard(db: AsyncSession, parent_user_id: uuid.UUID) -> dict:
    """Parent dashboard — aggregates child's data."""
    # Find linked student (via guardian_email matching parent email)
    child = await db.execute(text("""
        SELECT s.id FROM students s
        JOIN users u ON s.user_id = u.id
        WHERE s.guardian_email = (
            SELECT email FROM users WHERE id = :pid
        ) LIMIT 1
    """), {"pid": str(parent_user_id)})
    child_row = child.fetchone()

    if not child_row:
        return {"message": "No linked student found."}

    return await get_student_dashboard(db, uuid.UUID(str(child_row[0])))


async def get_attendance_analytics(
    db: AsyncSession, department_id: Optional[uuid.UUID]
) -> dict:
    params = {}
    dept_filter = ""
    if department_id:
        dept_filter = "WHERE s.department_id = :dept_id"
        params["dept_id"] = str(department_id)

    result = await db.execute(text(f"""
        SELECT
            ROUND(AVG(CASE WHEN ar.status IN ('present','late') THEN 100.0 ELSE 0.0 END), 1) as avg_pct,
            COUNT(DISTINCT s.id) as total_students,
            COUNT(DISTINCT CASE WHEN
                (SELECT COUNT(*) FILTER (WHERE ar2.status IN ('present','late'))
                 FROM attendance_records ar2 WHERE ar2.student_id = s.id) * 100.0 /
                NULLIF((SELECT COUNT(*) FROM attendance_records ar3 WHERE ar3.student_id = s.id), 0) < 75
            THEN s.id END) as below_75
        FROM students s
        LEFT JOIN attendance_records ar ON ar.student_id = s.id
        {dept_filter}
    """), params)
    row = result.fetchone()

    return {
        "average_attendance": float(row[0] or 0),
        "total_students": row[1] or 0,
        "students_below_75": row[2] or 0,
    }


async def get_performance_analytics(
    db: AsyncSession, batch_id: Optional[uuid.UUID]
) -> dict:
    params = {}
    filter_clause = ""
    if batch_id:
        filter_clause = "JOIN students s ON ap.student_id = s.id WHERE s.batch_id = :bid"
        params["bid"] = str(batch_id)

    result = await db.execute(text(f"""
        SELECT
            predicted_grade,
            COUNT(*) as count
        FROM ai_predictions ap
        {filter_clause}
        GROUP BY predicted_grade
        ORDER BY predicted_grade
    """), params)
    rows = result.fetchall()

    return {
        "grade_distribution": [
            {"grade": r[0], "count": r[1]} for r in rows
        ],
    }


async def get_fee_analytics(db: AsyncSession) -> dict:
    from app.services.fee_service import get_collection_analytics
    return await get_collection_analytics(db)


def _empty_teacher_dashboard():
    return {
        "total_students": 0, "today_sessions": 0,
        "avg_attendance": 0.0, "high_risk_students": 0, "upcoming_exams": [],
    }


def _empty_student_dashboard():
    return {
        "overall_attendance_pct": 0, "attendance_summary": [],
        "ai_prediction": None, "fee_status": None,
        "today_timetable": [], "notifications": [],
    }
