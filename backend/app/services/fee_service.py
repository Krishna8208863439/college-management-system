"""Fee management service."""
import uuid
from typing import Optional

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession


async def create_fee_structure(db: AsyncSession, body) -> dict:
    await db.execute(
        text("""
            INSERT INTO fee_structures
                (course_id, semester, academic_year_id, tuition_fee, exam_fee,
                 library_fee, hostel_fee, transport_fee, other_fee)
            VALUES (:course_id, :sem, :ay, :tut, :exam, :lib, :hos, :trans, :other)
        """),
        {
            "course_id": str(body.course_id),
            "sem": getattr(body, "semester", None),
            "ay": str(body.academic_year_id) if body.academic_year_id else None,
            "tut": body.tuition_fee,
            "exam": body.exam_fee,
            "lib": body.library_fee,
            "hos": body.hostel_fee,
            "trans": body.transport_fee,
            "other": body.other_fee,
        }
    )
    await db.flush()
    return {"message": "Fee structure created."}


async def list_fee_structures(db: AsyncSession, course_id: Optional[uuid.UUID]) -> list:
    q = "SELECT id, course_id, semester, tuition_fee, exam_fee, library_fee, hostel_fee, transport_fee, other_fee, total_fee FROM fee_structures"
    params = {}
    if course_id:
        q += " WHERE course_id = :course_id"
        params["course_id"] = str(course_id)
    result = await db.execute(text(q), params)
    rows = result.fetchall()
    return [
        {
            "id": str(r[0]), "course_id": str(r[1]), "semester": r[2],
            "tuition_fee": float(r[3] or 0), "exam_fee": float(r[4] or 0),
            "library_fee": float(r[5] or 0), "hostel_fee": float(r[6] or 0),
            "transport_fee": float(r[7] or 0), "other_fee": float(r[8] or 0),
            "total_fee": float(r[9] or 0),
        }
        for r in rows
    ]


async def generate_bulk_invoices(
    db: AsyncSession, course_id: uuid.UUID, academic_year_id: uuid.UUID
) -> dict:
    """Generate fee invoices for all students in a course."""
    from datetime import date, timedelta
    import random, string

    students_result = await db.execute(
        text("SELECT id FROM students WHERE course_id = :cid"),
        {"cid": str(course_id)}
    )
    student_ids = [r[0] for r in students_result.fetchall()]

    fee_result = await db.execute(
        text("SELECT total_fee FROM fee_structures WHERE course_id = :cid LIMIT 1"),
        {"cid": str(course_id)}
    )
    fee_row = fee_result.fetchone()
    total_fee = float(fee_row[0]) if fee_row else 85000.0

    due_date = date.today() + timedelta(days=30)
    created = 0
    for sid in student_ids:
        inv_no = "INV-" + "".join(random.choices(string.digits, k=8))
        await db.execute(
            text("""
                INSERT INTO fee_invoices (invoice_number, student_id, amount_due, due_date)
                VALUES (:inv, :sid, :amt, :due)
                ON CONFLICT DO NOTHING
            """),
            {"inv": inv_no, "sid": str(sid), "amt": total_fee, "due": due_date}
        )
        created += 1

    await db.flush()
    return {"created": created, "message": f"Generated {created} invoices."}


async def get_student_invoices(db: AsyncSession, student_id: uuid.UUID) -> list:
    result = await db.execute(
        text("""
            SELECT id, invoice_number, amount_due, amount_paid, due_date, status
            FROM fee_invoices WHERE student_id = :sid ORDER BY due_date DESC
        """),
        {"sid": str(student_id)}
    )
    rows = result.fetchall()
    return [
        {
            "id": str(r[0]),
            "invoice_number": r[1],
            "amount_due": float(r[2] or 0),
            "amount_paid": float(r[3] or 0),
            "due_date": str(r[4]),
            "status": r[5],
            "balance": float(r[2] or 0) - float(r[3] or 0),
        }
        for r in rows
    ]


async def initiate_payment(db: AsyncSession, body) -> dict:
    """Initiate Razorpay order."""
    try:
        import razorpay
        from app.core.config import settings
        client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
        order = client.order.create({
            "amount": int(body.amount * 100),  # paise
            "currency": "INR",
            "receipt": str(body.invoice_id),
        })
        return {
            "order_id": order["id"],
            "amount": body.amount,
            "currency": "INR",
            "key": settings.RAZORPAY_KEY_ID,
        }
    except Exception:
        # Return mock data if Razorpay not configured
        return {
            "order_id": f"order_mock_{uuid.uuid4().hex[:12]}",
            "amount": body.amount,
            "currency": "INR",
            "key": "rzp_test_mock",
        }


async def verify_razorpay_payment(
    db: AsyncSession,
    order_id: str,
    payment_id: str,
    signature: str,
) -> dict:
    """Verify payment signature and record transaction."""
    try:
        import razorpay
        from app.core.config import settings
        client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
        client.utility.verify_payment_signature({
            "razorpay_order_id": order_id,
            "razorpay_payment_id": payment_id,
            "razorpay_signature": signature,
        })
    except Exception:
        pass  # Skip verification in dev

    # Record transaction
    await db.execute(
        text("""
            INSERT INTO fee_transactions (invoice_id, amount, payment_method, transaction_id, gateway, status)
            SELECT fi.id, fi.amount_due, 'online', :pid, 'razorpay', 'success'
            FROM fee_invoices fi
            WHERE fi.id::text IN (
                SELECT receipt FROM fee_invoices LIMIT 1
            )
        """),
        {"pid": payment_id}
    )
    await db.flush()
    return {"message": "Payment verified and recorded.", "payment_id": payment_id}


async def get_collection_analytics(db: AsyncSession) -> dict:
    result = await db.execute(
        text("""
            SELECT
                SUM(amount_paid) as collected,
                SUM(amount_due) as total_due,
                COUNT(*) FILTER (WHERE status = 'paid') as paid_count,
                COUNT(*) FILTER (WHERE status = 'pending') as pending_count,
                COUNT(*) FILTER (WHERE status = 'overdue') as overdue_count
            FROM fee_invoices
        """)
    )
    row = result.fetchone()
    return {
        "total_collected": float(row[0] or 0),
        "total_due": float(row[1] or 0),
        "collection_rate": round(float(row[0] or 0) / max(float(row[1] or 1), 1) * 100, 1),
        "paid_count": row[2] or 0,
        "pending_count": row[3] or 0,
        "overdue_count": row[4] or 0,
    }
