"""Library management service."""
import uuid
from datetime import date, timedelta
from typing import Optional

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession


async def add_book(db: AsyncSession, body) -> dict:
    result = await db.execute(
        text("""
            INSERT INTO books (isbn, title, author, publisher, edition, category,
                               total_copies, available_copies, location)
            VALUES (:isbn, :title, :author, :pub, :ed, :cat, :total, :avail, :loc)
            RETURNING id
        """),
        {
            "isbn": getattr(body, "isbn", None),
            "title": body.title,
            "author": getattr(body, "author", None),
            "pub": getattr(body, "publisher", None),
            "ed": getattr(body, "edition", None),
            "cat": getattr(body, "category", None),
            "total": body.total_copies,
            "avail": body.total_copies,
            "loc": getattr(body, "location", None),
        }
    )
    book_id = result.scalar()
    await db.flush()
    return {"id": str(book_id), "title": body.title, "message": "Book added."}


async def search_books(
    db: AsyncSession,
    query: Optional[str],
    category: Optional[str],
    page: int,
    limit: int,
) -> dict:
    conditions = []
    params: dict = {}

    if query:
        conditions.append("(title ILIKE :q OR author ILIKE :q OR isbn ILIKE :q)")
        params["q"] = f"%{query}%"
    if category:
        conditions.append("category = :cat")
        params["cat"] = category

    where = ("WHERE " + " AND ".join(conditions)) if conditions else ""

    count_result = await db.execute(
        text(f"SELECT COUNT(*) FROM books {where}"), params
    )
    total = count_result.scalar() or 0

    params["limit"] = limit
    params["offset"] = (page - 1) * limit
    result = await db.execute(
        text(f"""
            SELECT id, isbn, title, author, publisher, category,
                   total_copies, available_copies, location
            FROM books {where}
            ORDER BY title
            LIMIT :limit OFFSET :offset
        """),
        params
    )
    rows = result.fetchall()

    return {
        "items": [
            {
                "id": str(r[0]),
                "isbn": r[1],
                "title": r[2],
                "author": r[3],
                "publisher": r[4],
                "category": r[5],
                "total_copies": r[6],
                "available_copies": r[7],
                "location": r[8],
                "is_available": (r[7] or 0) > 0,
            }
            for r in rows
        ],
        "total": total,
        "page": page,
        "limit": limit,
    }


async def issue_book(
    db: AsyncSession,
    book_id: uuid.UUID,
    student_id: uuid.UUID,
    issued_by: uuid.UUID,
) -> dict:
    # Check availability
    avail_result = await db.execute(
        text("SELECT available_copies FROM books WHERE id = :bid"),
        {"bid": str(book_id)}
    )
    avail_row = avail_result.fetchone()
    if not avail_row or avail_row[0] < 1:
        raise ValueError("Book not available for issue.")

    # Check student's existing issues (max 4 books)
    current_issues = await db.execute(
        text("SELECT COUNT(*) FROM book_issues WHERE student_id = :sid AND status = 'issued'"),
        {"sid": str(student_id)}
    )
    if (current_issues.scalar() or 0) >= 4:
        raise ValueError("Student has reached maximum book limit (4).")

    due_date = date.today() + timedelta(days=14)

    result = await db.execute(
        text("""
            INSERT INTO book_issues (book_id, student_id, issued_date, due_date, issued_by)
            VALUES (:bid, :sid, CURRENT_DATE, :due, :by)
            RETURNING id
        """),
        {
            "bid": str(book_id),
            "sid": str(student_id),
            "due": due_date,
            "by": str(issued_by),
        }
    )
    issue_id = result.scalar()

    # Decrement available copies
    await db.execute(
        text("UPDATE books SET available_copies = available_copies - 1 WHERE id = :bid"),
        {"bid": str(book_id)}
    )
    await db.flush()

    return {
        "issue_id": str(issue_id),
        "due_date": str(due_date),
        "message": "Book issued successfully.",
    }


async def return_book(db: AsyncSession, issue_id: uuid.UUID) -> dict:
    # Get issue details
    result = await db.execute(
        text("SELECT book_id, due_date, status FROM book_issues WHERE id = :iid"),
        {"iid": str(issue_id)}
    )
    row = result.fetchone()
    if not row:
        raise ValueError("Issue record not found.")
    if row[2] == "returned":
        raise ValueError("Book already returned.")

    # Calculate late fee (₹2 per day)
    today = date.today()
    due_date = row[1]
    late_days = max(0, (today - due_date).days)
    late_fee = late_days * 2.0

    await db.execute(
        text("""
            UPDATE book_issues
            SET returned_date = CURRENT_DATE,
                status = 'returned',
                late_fee = :fee
            WHERE id = :iid
        """),
        {"fee": late_fee, "iid": str(issue_id)}
    )

    # Increment available copies
    await db.execute(
        text("UPDATE books SET available_copies = available_copies + 1 WHERE id = :bid"),
        {"bid": str(row[0])}
    )
    await db.flush()

    return {
        "message": "Book returned successfully.",
        "late_fee": late_fee,
        "late_days": late_days,
    }


async def get_student_book_history(db: AsyncSession, student_id: uuid.UUID) -> list:
    result = await db.execute(
        text("""
            SELECT bi.id, b.title, b.author, bi.issued_date,
                   bi.due_date, bi.returned_date, bi.late_fee, bi.status
            FROM book_issues bi
            JOIN books b ON bi.book_id = b.id
            WHERE bi.student_id = :sid
            ORDER BY bi.issued_date DESC
        """),
        {"sid": str(student_id)}
    )
    rows = result.fetchall()
    return [
        {
            "issue_id": str(r[0]),
            "title": r[1],
            "author": r[2],
            "issued_date": str(r[3]),
            "due_date": str(r[4]),
            "returned_date": str(r[5]) if r[5] else None,
            "late_fee": float(r[6] or 0),
            "status": r[7],
            "is_overdue": (not r[5]) and (date.today() > r[4]),
        }
        for r in rows
    ]
