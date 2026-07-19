"""Fee management endpoints."""
import uuid
from typing import Annotated
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role

router = APIRouter(prefix="/fees", tags=["Fee Management"])


class FeeStructureCreate(BaseModel):
    course_id: uuid.UUID
    semester: int | None = None
    academic_year_id: uuid.UUID | None = None
    tuition_fee: float = 0
    exam_fee: float = 0
    library_fee: float = 0
    hostel_fee: float = 0
    transport_fee: float = 0
    other_fee: float = 0


class PaymentInitiate(BaseModel):
    invoice_id: uuid.UUID
    amount: float
    payment_method: str = "online"  # online | cash | dd


@router.post("/structures", status_code=201)
async def create_fee_structure(
    body: FeeStructureCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_role("admin")),
):
    from app.services.fee_service import create_fee_structure
    return await create_fee_structure(db, body)


@router.get("/structures")
async def list_fee_structures(
    db: Annotated[AsyncSession, Depends(get_db)],
    course_id: uuid.UUID | None = Query(default=None),
    current_user=Depends(get_current_user),
):
    from app.services.fee_service import list_fee_structures
    return await list_fee_structures(db, course_id)


@router.post("/invoices/generate")
async def generate_invoices(
    course_id: uuid.UUID,
    academic_year_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_role("admin")),
):
    """Bulk-generate fee invoices for all students in a course."""
    from app.services.fee_service import generate_bulk_invoices
    return await generate_bulk_invoices(db, course_id, academic_year_id)


@router.get("/invoices/student/{student_id}")
async def get_student_invoices(
    student_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(get_current_user),
):
    from app.services.fee_service import get_student_invoices
    return await get_student_invoices(db, student_id)


@router.post("/pay/initiate")
async def initiate_payment(
    body: PaymentInitiate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(get_current_user),
):
    """Initiate online payment via Razorpay."""
    from app.services.fee_service import initiate_payment
    return await initiate_payment(db, body)


@router.post("/pay/verify")
async def verify_payment(
    razorpay_order_id: str,
    razorpay_payment_id: str,
    razorpay_signature: str,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(get_current_user),
):
    """Verify Razorpay payment signature and record transaction."""
    from app.services.fee_service import verify_razorpay_payment
    return await verify_razorpay_payment(
        db, razorpay_order_id, razorpay_payment_id, razorpay_signature
    )


@router.get("/invoices/{invoice_id}/receipt/pdf")
async def download_receipt(
    invoice_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(get_current_user),
):
    from fastapi.responses import StreamingResponse
    from app.services.report_service import generate_fee_receipt_pdf
    pdf = await generate_fee_receipt_pdf(db, invoice_id)
    return StreamingResponse(
        pdf, media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=receipt_{invoice_id}.pdf"},
    )


@router.get("/analytics/collection")
async def fee_collection_analytics(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_role("admin")),
):
    from app.services.fee_service import get_collection_analytics
    return await get_collection_analytics(db)
