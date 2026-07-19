"""Notice and Event service."""
import uuid
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


async def create_notice(db: AsyncSession, body, created_by: uuid.UUID) -> dict:
    result = await db.execute(
        text("""
            INSERT INTO notices (title, content, category, target_role, is_pinned, created_by)
            VALUES (:title, :content, :cat, :role, :pinned, :by)
            RETURNING id
        """),
        {
            "title": body.title,
            "content": body.content,
            "cat": body.category,
            "role": body.target_role,
            "pinned": body.is_pinned,
            "by": str(created_by),
        }
    )
    notice_id = result.scalar()
    await db.flush()
    return {"id": str(notice_id), "message": "Notice created."}


async def list_notices(
    db: AsyncSession, role: str, category=None, page: int = 1, limit: int = 20
) -> dict:
    params: dict = {"role": role, "limit": limit, "offset": (page - 1) * limit}
    cat_filter = ""
    if category:
        cat_filter = "AND category = :cat"
        params["cat"] = category

    result = await db.execute(
        text(f"""
            SELECT id, title, content, category, target_role, is_pinned, published_at
            FROM notices
            WHERE (target_role = 'all' OR target_role = :role)
            AND (expires_at IS NULL OR expires_at > NOW())
            {cat_filter}
            ORDER BY is_pinned DESC, published_at DESC
            LIMIT :limit OFFSET :offset
        """),
        params
    )
    rows = result.fetchall()
    count_result = await db.execute(
        text(f"""
            SELECT COUNT(*) FROM notices
            WHERE (target_role = 'all' OR target_role = :role)
            AND (expires_at IS NULL OR expires_at > NOW())
            {cat_filter}
        """),
        params
    )
    total = count_result.scalar() or 0

    return {
        "items": [
            {
                "id": str(r[0]),
                "title": r[1],
                "content": r[2],
                "category": r[3],
                "target_role": r[4],
                "is_pinned": r[5],
                "published_at": str(r[6]),
            }
            for r in rows
        ],
        "total": total,
        "page": page,
    }


async def create_event(db: AsyncSession, body, created_by: uuid.UUID) -> dict:
    result = await db.execute(
        text("""
            INSERT INTO events (title, description, event_date, end_date, venue, event_type, created_by)
            VALUES (:title, :desc, :edate, :eend, :venue, :etype, :by)
            RETURNING id
        """),
        {
            "title": body.title,
            "desc": getattr(body, "description", None),
            "edate": body.event_date,
            "eend": getattr(body, "end_date", None),
            "venue": getattr(body, "venue", None),
            "etype": body.event_type,
            "by": str(created_by),
        }
    )
    event_id = result.scalar()
    await db.flush()
    return {"id": str(event_id), "message": "Event created."}


async def list_events(db: AsyncSession) -> list:
    result = await db.execute(
        text("""
            SELECT id, title, description, event_date, end_date, venue, event_type
            FROM events
            WHERE event_date >= CURRENT_DATE - INTERVAL '30 days'
            ORDER BY event_date ASC
        """)
    )
    rows = result.fetchall()
    return [
        {
            "id": str(r[0]),
            "title": r[1],
            "description": r[2],
            "event_date": str(r[3]),
            "end_date": str(r[4]) if r[4] else None,
            "venue": r[5],
            "event_type": r[6],
        }
        for r in rows
    ]
