"""
Dashboard API — aggregated stats for Admin, Teacher, Student, Parent dashboards.
"""
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import (get_current_user, require_role,
                                   require_teacher_or_admin)

router = APIRouter(prefix="/dashboard", tags=["Dashboards"])


@router.get("/admin")
async def admin_dashboard(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_role("admin")),
):
    """
    Admin dashboard stats:
    - Total students, teachers, departments
    - Attendance percentage today
    - Fee collection summary
    - Recent AI insights
    - Department-wise student distribution
    - Recent audit logs
    """
    from app.services.dashboard_service import get_admin_dashboard
    return await get_admin_dashboard(db)


@router.get("/teacher")
async def teacher_dashboard(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_teacher_or_admin),
):
    """
    Teacher dashboard:
    - Today's classes
    - Attendance overview for assigned batches
    - Students at risk (AI predictions)
    - Recent assignment submissions
    - Upcoming exams
    """
    from app.services.dashboard_service import get_teacher_dashboard
    teacher_id = None
    if hasattr(current_user, 'teacher_profile') and current_user.teacher_profile:
        teacher_id = current_user.teacher_profile.id
    return await get_teacher_dashboard(db, teacher_id)


@router.get("/student")
async def student_dashboard(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_role("student")),
):
    """
    Student dashboard:
    - Attendance summary across subjects
    - Latest exam results
    - AI performance prediction
    - Upcoming assignments
    - Fee status
    - Today's timetable
    - Recent notifications
    """
    from app.services.dashboard_service import get_student_dashboard
    student_id = None
    if hasattr(current_user, 'student_profile') and current_user.student_profile:
        student_id = current_user.student_profile.id
    return await get_student_dashboard(db, student_id)


@router.get("/parent")
async def parent_dashboard(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_role("parent")),
):
    """
    Parent dashboard:
    - Child's attendance % across subjects
    - Latest exam results
    - AI performance summary
    - Fee payment status
    - Recent notifications about the child
    """
    from app.services.dashboard_service import get_parent_dashboard
    return await get_parent_dashboard(db, parent_user_id=current_user.id)


@router.get("/analytics/attendance")
async def attendance_analytics(
    db: Annotated[AsyncSession, Depends(get_db)],
    department_id: uuid.UUID | None = None,
    current_user=Depends(require_teacher_or_admin),
):
    """Get attendance analytics charts data."""
    from app.services.dashboard_service import get_attendance_analytics
    return await get_attendance_analytics(db, department_id)


@router.get("/analytics/performance")
async def performance_analytics(
    db: Annotated[AsyncSession, Depends(get_db)],
    batch_id: uuid.UUID | None = None,
    current_user=Depends(require_teacher_or_admin),
):
    """Get performance analytics: grade distribution, trend charts."""
    from app.services.dashboard_service import get_performance_analytics
    return await get_performance_analytics(db, batch_id)


@router.get("/analytics/fees")
async def fee_analytics(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_role("admin")),
):
    """Get fee collection analytics."""
    from app.services.dashboard_service import get_fee_analytics
    return await get_fee_analytics(db)
