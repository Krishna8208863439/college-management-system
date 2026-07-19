"""
Face recognition service: enrollment, recognition, attendance marking.
Bridges the face engine AI layer with the DB layer.
"""
import pickle
import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.face_recognition.face_engine import face_engine
from app.models.academic import Student
from app.models.attendance import AttendanceRecord, AttendanceSession, FaceRecognitionLog


async def preload_face_embeddings() -> None:
    """Load all registered student face embeddings from DB into the face engine."""
    from app.core.database import AsyncSessionLocal

    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(Student.id, Student.face_encoding).where(Student.face_registered == True)
        )
        rows = result.fetchall()
        embeddings = {}
        for student_id, encoding_bytes in rows:
            if encoding_bytes:
                embeddings[str(student_id)] = encoding_bytes
        face_engine.load_embeddings(embeddings)


async def enroll_student_face(
    db: AsyncSession, student_id: uuid.UUID, image_bytes_list: list[bytes]
) -> dict:
    """Enroll a student's face: extract embeddings and persist to DB."""
    # Get student
    result = await db.execute(select(Student).where(Student.id == student_id))
    student = result.scalar_one_or_none()
    if not student:
        raise ValueError(f"Student {student_id} not found.")

    # Train on multiple images
    embedding = face_engine.enroll_student(str(student_id), image_bytes_list)

    # Persist to DB
    student.face_encoding = pickle.dumps(embedding)
    student.face_registered = True
    await db.flush()

    return {
        "student_id": str(student_id),
        "enrolled": True,
        "images_used": len(image_bytes_list),
        "message": "Face enrolled successfully. Recognition is now active.",
    }


async def process_recognition_frame(
    db: AsyncSession, session_id: uuid.UUID, frame_bytes: bytes
) -> dict:
    """
    Process a single frame:
    1. Run face recognition
    2. Mark attendance for recognized students (with cooldown check)
    3. Log the recognition event
    """
    # Verify session exists
    result = await db.execute(
        select(AttendanceSession).where(AttendanceSession.id == session_id)
    )
    session = result.scalar_one_or_none()
    if not session:
        return {"error": "Session not found."}

    if session.is_finalized:
        return {"error": "Session already finalized."}

    # Run recognition
    recognition_result = face_engine.recognize_frame(frame_bytes)

    newly_marked = []
    for face in recognition_result.get("recognized", []):
        student_id = uuid.UUID(face["student_id"])
        confidence = face["confidence"]

        # Check if already marked in this session
        existing = await db.execute(
            select(AttendanceRecord).where(
                AttendanceRecord.session_id == session_id,
                AttendanceRecord.student_id == student_id,
            )
        )
        if existing.scalar_one_or_none():
            continue  # Already marked; skip

        # Mark as present
        record = AttendanceRecord(
            session_id=session_id,
            student_id=student_id,
            status="present",
            marked_by="face_ai",
            confidence=confidence,
        )
        db.add(record)
        newly_marked.append({
            "student_id": str(student_id),
            "confidence": confidence,
        })

    # Log recognition event
    log_entry = FaceRecognitionLog(
        session_id=session_id,
        detected_faces=recognition_result.get("total_faces", 0),
        recognized_ids={"ids": [f["student_id"] for f in recognition_result.get("recognized", [])]},
        unknown_count=recognition_result.get("unknown", 0),
        processing_ms=recognition_result.get("processing_ms", 0),
    )
    db.add(log_entry)
    await db.flush()

    return {
        "recognized": recognition_result.get("recognized", []),
        "newly_marked": newly_marked,
        "unknown": recognition_result.get("unknown", 0),
        "total_faces": recognition_result.get("total_faces", 0),
        "processing_ms": recognition_result.get("processing_ms", 0),
    }
