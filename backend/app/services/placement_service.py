"""Placement management service."""
import uuid
from typing import Optional

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


async def create_drive(db: AsyncSession, body) -> dict:
    result = await db.execute(
        text("""
            INSERT INTO placement_drives
                (company_name, job_role, job_description, package_lpa, min_cgpa,
                 eligible_departments, application_deadline, drive_date, venue, process_details)
            VALUES
                (:company, :role, :desc, :pkg, :cgpa,
                 :depts::jsonb, :deadline, :drive_date, :venue, :process)
            RETURNING id
        """),
        {
            "company": body.company_name,
            "role": body.job_role,
            "desc": getattr(body, "job_description", None),
            "pkg": getattr(body, "package_lpa", None),
            "cgpa": body.min_cgpa,
            "depts": str(body.eligible_departments),
            "deadline": getattr(body, "application_deadline", None),
            "drive_date": getattr(body, "drive_date", None),
            "venue": getattr(body, "venue", None),
            "process": getattr(body, "process_details", None),
        }
    )
    drive_id = result.scalar()
    await db.flush()
    return {"drive_id": str(drive_id), "company": body.company_name, "message": "Drive created."}


async def list_drives(db: AsyncSession, status: Optional[str]) -> list:
    params: dict = {}
    where = ""
    if status:
        where = "WHERE status = :status"
        params["status"] = status

    result = await db.execute(
        text(f"""
            SELECT id, company_name, job_role, package_lpa, min_cgpa,
                   application_deadline, drive_date, status
            FROM placement_drives {where}
            ORDER BY created_at DESC
        """),
        params
    )
    rows = result.fetchall()
    return [
        {
            "id": str(r[0]),
            "company_name": r[1],
            "job_role": r[2],
            "package_lpa": float(r[3]) if r[3] else None,
            "min_cgpa": float(r[4]) if r[4] else 6.0,
            "application_deadline": str(r[5]) if r[5] else None,
            "drive_date": str(r[6]) if r[6] else None,
            "status": r[7],
        }
        for r in rows
    ]


async def apply_to_drive(
    db: AsyncSession, drive_id: uuid.UUID, student_id: Optional[uuid.UUID]
) -> dict:
    if not student_id:
        raise ValueError("Student profile not found.")

    # Check eligibility
    eligibility = await db.execute(
        text("""
            SELECT pd.min_cgpa, sr.cgpa
            FROM placement_drives pd
            LEFT JOIN (
                SELECT student_id, MAX(cgpa) as cgpa
                FROM semester_results
                WHERE student_id = :sid
                GROUP BY student_id
            ) sr ON TRUE
            WHERE pd.id = :did
        """),
        {"did": str(drive_id), "sid": str(student_id)}
    )
    row = eligibility.fetchone()
    if row and row[1] and row[0] and float(row[1]) < float(row[0]):
        raise ValueError(
            f"Not eligible. Required CGPA: {row[0]}, Your CGPA: {row[1]}"
        )

    await db.execute(
        text("""
            INSERT INTO placement_applications (drive_id, student_id)
            VALUES (:did, :sid)
            ON CONFLICT (drive_id, student_id) DO NOTHING
        """),
        {"did": str(drive_id), "sid": str(student_id)}
    )
    await db.flush()
    return {"message": "Application submitted successfully.", "drive_id": str(drive_id)}


async def get_drive_applicants(db: AsyncSession, drive_id: uuid.UUID) -> dict:
    result = await db.execute(
        text("""
            SELECT pa.id, pa.student_id, s.roll_number, u.email, pa.status, pa.applied_at
            FROM placement_applications pa
            JOIN students s ON pa.student_id = s.id
            JOIN users u ON s.user_id = u.id
            WHERE pa.drive_id = :did
            ORDER BY pa.applied_at DESC
        """),
        {"did": str(drive_id)}
    )
    rows = result.fetchall()
    return {
        "drive_id": str(drive_id),
        "total_applicants": len(rows),
        "applicants": [
            {
                "application_id": str(r[0]),
                "student_id": str(r[1]),
                "roll_number": r[2],
                "email": r[3],
                "status": r[4],
                "applied_at": str(r[5]),
            }
            for r in rows
        ],
    }


async def get_placement_analytics(db: AsyncSession) -> dict:
    total_drives = await db.execute(text("SELECT COUNT(*) FROM placement_drives"))
    total_placed = await db.execute(
        text("SELECT COUNT(*) FROM placement_applications WHERE status = 'selected'")
    )
    total_applications = await db.execute(
        text("SELECT COUNT(*) FROM placement_applications")
    )
    top_companies = await db.execute(
        text("""
            SELECT pd.company_name, COUNT(pa.id) as applicants,
                   COUNT(pa.id) FILTER (WHERE pa.status = 'selected') as placed
            FROM placement_drives pd
            LEFT JOIN placement_applications pa ON pa.drive_id = pd.id
            GROUP BY pd.company_name
            ORDER BY placed DESC LIMIT 10
        """)
    )
    avg_package = await db.execute(
        text("SELECT ROUND(AVG(package_lpa)::numeric, 2) FROM placement_drives WHERE package_lpa > 0")
    )

    return {
        "total_drives": total_drives.scalar() or 0,
        "total_placed": total_placed.scalar() or 0,
        "total_applications": total_applications.scalar() or 0,
        "placement_rate": round(
            (total_placed.scalar() or 0) /
            max(await _total_eligible_students(db), 1) * 100, 1
        ),
        "average_package_lpa": float(avg_package.scalar() or 0),
        "top_companies": [
            {"company": r[0], "applicants": r[1], "placed": r[2]}
            for r in top_companies.fetchall()
        ],
    }


async def _total_eligible_students(db: AsyncSession) -> int:
    result = await db.execute(text("SELECT COUNT(*) FROM students"))
    return result.scalar() or 1
