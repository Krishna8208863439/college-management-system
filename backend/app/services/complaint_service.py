"""Complaint and Feedback service."""
import uuid
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


async def create_complaint(db: AsyncSession, body, user_id: uuid.UUID) -> dict:
    result = await db.execute(
        text("""
            INSERT INTO complaints (user_id, category, subject, description, priority)
            VALUES (:uid, :cat, :subj, :desc, :prio)
            RETURNING id
        """),
        {
            "uid": str(user_id),
            "cat": body.category,
            "subj": body.subject,
            "desc": body.description,
            "prio": body.priority,
        }
    )
    complaint_id = result.scalar()
    await db.flush()
    return {"id": str(complaint_id), "message": "Complaint submitted. We will respond within 48 hours."}


async def list_complaints(db: AsyncSession, status=None, category=None) -> dict:
    conditions = []
    params: dict = {}
    if status:
        conditions.append("status = :status")
        params["status"] = status
    if category:
        conditions.append("category = :cat")
        params["cat"] = category

    where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
    result = await db.execute(
        text(f"""
            SELECT id, user_id, category, subject, priority, status, created_at, resolved_at
            FROM complaints {where}
            ORDER BY
                CASE priority WHEN 'high' THEN 1 WHEN 'medium' THEN 2 ELSE 3 END,
                created_at DESC
        """),
        params
    )
    rows = result.fetchall()
    return {
        "items": [
            {
                "id": str(r[0]),
                "user_id": str(r[1]),
                "category": r[2],
                "subject": r[3],
                "priority": r[4],
                "status": r[5],
                "created_at": str(r[6]),
                "resolved_at": str(r[7]) if r[7] else None,
            }
            for r in rows
        ],
        "total": len(rows),
    }


async def get_user_complaints(db: AsyncSession, user_id: uuid.UUID) -> list:
    result = await db.execute(
        text("""
            SELECT id, category, subject, priority, status, resolution, created_at
            FROM complaints WHERE user_id = :uid ORDER BY created_at DESC
        """),
        {"uid": str(user_id)}
    )
    rows = result.fetchall()
    return [
        {
            "id": str(r[0]),
            "category": r[1],
            "subject": r[2],
            "priority": r[3],
            "status": r[4],
            "resolution": r[5],
            "created_at": str(r[6]),
        }
        for r in rows
    ]


async def resolve_complaint(
    db: AsyncSession, complaint_id: uuid.UUID, body, resolved_by: uuid.UUID
) -> dict:
    await db.execute(
        text("""
            UPDATE complaints
            SET status = :status,
                resolution = :resolution,
                assigned_to = :by,
                resolved_at = NOW()
            WHERE id = :cid
        """),
        {
            "status": body.status,
            "resolution": body.resolution,
            "by": str(resolved_by),
            "cid": str(complaint_id),
        }
    )
    await db.flush()
    return {"message": "Complaint resolved.", "complaint_id": str(complaint_id)}


async def create_feedback(db: AsyncSession, body, user_id: uuid.UUID) -> dict:
    result = await db.execute(
        text("""
            INSERT INTO feedback (user_id, target_type, target_id, rating, comment, is_anonymous)
            VALUES (:uid, :ttype, :tid, :rating, :comment, :anon)
            RETURNING id
        """),
        {
            "uid": str(user_id),
            "ttype": body.target_type,
            "tid": str(body.target_id) if body.target_id else None,
            "rating": body.rating,
            "comment": getattr(body, "comment", None),
            "anon": body.is_anonymous,
        }
    )
    feedback_id = result.scalar()
    await db.flush()
    return {"id": str(feedback_id), "message": "Feedback submitted. Thank you!"}
