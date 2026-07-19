"""
Attendance API endpoints.
- Manual attendance marking
- Face recognition attendance (WebSocket stream)
- Attendance reports and analytics
"""
import base64
import json
import uuid
from datetime import date
from typing import Annotated

from fastapi import (APIRouter, Depends, HTTPException, Query, UploadFile,
                     WebSocket, WebSocketDisconnect, status)
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import (get_current_user, require_role,
                                   require_teacher_or_admin)

router = APIRouter(prefix="/attendance", tags=["Attendance"])


# ─── Schemas ─────────────────────────────────────────────────────────────────

class AttendanceMarkRequest(BaseModel):
    session_id: uuid.UUID
    records: list[dict]  # [{"student_id": "...", "status": "present|absent|late"}]


class CreateSessionRequest(BaseModel):
    subject_id: uuid.UUID
    batch_id: uuid.UUID
    session_date: date
    session_type: str = "manual"  # manual | face_recognition


class AttendanceFilter(BaseModel):
    student_id: uuid.UUID | None = None
    subject_id: uuid.UUID | None = None
    start_date: date | None = None
    end_date: date | None = None


# ─── Endpoints ────────────────────────────────────────────────────────────────

@router.post("/sessions", status_code=201)
async def create_session(
    body: CreateSessionRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_teacher_or_admin),
):
    """Create a new attendance session for a class."""
    from app.services.attendance_service import create_attendance_session
    session = await create_attendance_session(
        db=db,
        teacher_id=current_user.teacher_profile.id if hasattr(current_user, 'teacher_profile') else None,
        subject_id=body.subject_id,
        batch_id=body.batch_id,
        session_date=body.session_date,
        session_type=body.session_type,
    )
    return {"session_id": str(session.id), "message": "Session created."}


@router.post("/mark")
async def mark_attendance(
    body: AttendanceMarkRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_teacher_or_admin),
):
    """Manually mark attendance for a session."""
    from app.services.attendance_service import mark_attendance_batch
    result = await mark_attendance_batch(
        db=db,
        session_id=body.session_id,
        records=body.records,
    )
    return result


@router.get("/sessions/{session_id}/records")
async def get_session_records(
    session_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(get_current_user),
):
    """Get all attendance records for a specific session."""
    from app.services.attendance_service import get_session_records
    return await get_session_records(db, session_id)


@router.get("/students/{student_id}/summary")
async def get_student_summary(
    student_id: uuid.UUID,
    subject_id: uuid.UUID | None = Query(default=None),
    db: Annotated[AsyncSession, Depends(get_db)] = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Get attendance summary for a student.
    Returns total classes, present count, absent count, percentage.
    """
    from app.services.attendance_service import get_student_attendance_summary
    return await get_student_attendance_summary(db, student_id, subject_id)


@router.get("/batch/{batch_id}/report")
async def get_batch_report(
    batch_id: uuid.UUID,
    subject_id: uuid.UUID | None = Query(default=None),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    db: Annotated[AsyncSession, Depends(get_db)] = Depends(get_db),
    current_user=Depends(require_teacher_or_admin),
):
    """Get full attendance report for a batch."""
    from app.services.attendance_service import get_batch_attendance_report
    return await get_batch_attendance_report(db, batch_id, subject_id, start_date, end_date)


@router.get("/students/{student_id}/report/pdf")
async def download_attendance_pdf(
    student_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)] = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Download attendance report as PDF."""
    from fastapi.responses import StreamingResponse
    from app.services.report_service import generate_attendance_pdf
    pdf_buffer = await generate_attendance_pdf(db, student_id)
    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=attendance_{student_id}.pdf"},
    )


@router.get("/students/{student_id}/report/excel")
async def download_attendance_excel(
    student_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)] = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Download attendance report as Excel."""
    from fastapi.responses import StreamingResponse
    from app.services.report_service import generate_attendance_excel
    excel_buffer = await generate_attendance_excel(db, student_id)
    return StreamingResponse(
        excel_buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=attendance_{student_id}.xlsx"},
    )


# ─── Face Recognition Endpoints ───────────────────────────────────────────────

@router.post("/face/enroll/{student_id}")
async def enroll_student_face(
    student_id: uuid.UUID,
    images: list[UploadFile],
    db: Annotated[AsyncSession, Depends(get_db)] = Depends(get_db),
    current_user=Depends(require_role("admin", "teacher")),
):
    """
    Enroll a student's face for recognition.
    Upload 5+ clear face images.
    """
    from app.services.face_service import enroll_student_face

    if len(images) < 5:
        raise HTTPException(
            status_code=400,
            detail="Minimum 5 face images required for reliable recognition."
        )

    image_bytes_list = [await img.read() for img in images]
    result = await enroll_student_face(db, student_id, image_bytes_list)
    return result


@router.post("/face/recognize/frame")
async def recognize_frame(
    session_id: uuid.UUID,
    frame: UploadFile,
    db: Annotated[AsyncSession, Depends(get_db)] = Depends(get_db),
    current_user=Depends(require_teacher_or_admin),
):
    """
    Identify faces in a single captured frame and mark attendance.
    Used for single-shot recognition (not streaming).
    """
    from app.services.face_service import process_recognition_frame

    frame_bytes = await frame.read()
    result = await process_recognition_frame(db, session_id, frame_bytes)
    return result


@router.websocket("/face/live/{session_id}")
async def face_recognition_live(
    websocket: WebSocket,
    session_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    """
    WebSocket endpoint for live face recognition attendance.

    Client sends: {"frame": "<base64_encoded_image>"}
    Server responds: {
        "recognized": [{"student_id": "...", "name": "...", "confidence": 0.95}],
        "unknown": 1,
        "total_faces": 3,
        "processing_ms": 145
    }
    """
    await websocket.accept()

    from app.services.face_service import process_recognition_frame
    from app.ai.face_recognition.face_engine import face_engine

    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            frame_b64 = message.get("frame", "")

            if not frame_b64:
                continue

            # Decode base64 frame
            frame_bytes = base64.b64decode(frame_b64)

            # Run recognition
            result = await process_recognition_frame(db, session_id, frame_bytes)

            await websocket.send_json(result)

    except WebSocketDisconnect:
        pass
    except Exception as e:
        await websocket.send_json({"error": str(e)})
        await websocket.close()
