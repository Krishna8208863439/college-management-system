"""
Prediction service: orchestrates data gathering + AI prediction + persistence.
"""
import uuid
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
import pandas as pd

from app.models.ai_prediction import AIPrediction
from app.models.academic import Student
from app.models.attendance import AttendanceRecord, AttendanceSession


async def save_prediction(
    db: AsyncSession, student_id: uuid.UUID, semester: int, data: dict
) -> AIPrediction:
    """Persist a prediction result to the database."""
    # Remove or replace previous prediction for same student+semester
    from sqlalchemy import delete
    await db.execute(
        delete(AIPrediction).where(
            AIPrediction.student_id == student_id,
            AIPrediction.semester == semester,
        )
    )

    pred = AIPrediction(
        student_id=student_id,
        semester=semester,
        attendance_pct=data.get("attendance_pct"),
        internal_avg=data.get("internal_avg"),
        assignment_avg=data.get("assignment_avg"),
        quiz_avg=data.get("quiz_avg"),
        prev_gpa=data.get("prev_gpa"),
        participation=data.get("participation"),
        predicted_grade=data.get("predicted_grade"),
        failure_probability=data.get("failure_probability"),
        risk_level=data.get("risk_level"),
        predicted_sgpa=data.get("predicted_sgpa"),
        model_used=data.get("model_used"),
        model_accuracy=data.get("model_accuracy"),
        confidence_score=data.get("confidence_score"),
        suggestions=data.get("suggestions", []),
    )
    db.add(pred)
    await db.flush()
    return pred


async def get_student_predictions(
    db: AsyncSession, student_id: uuid.UUID
) -> list[dict]:
    """Get all historical predictions for a student, ordered by semester."""
    result = await db.execute(
        select(AIPrediction)
        .where(AIPrediction.student_id == student_id)
        .order_by(AIPrediction.semester)
    )
    predictions = result.scalars().all()
    return [
        {
            "id": str(p.id),
            "semester": p.semester,
            "predicted_grade": p.predicted_grade,
            "failure_probability": p.failure_probability,
            "risk_level": p.risk_level,
            "predicted_sgpa": p.predicted_sgpa,
            "model_used": p.model_used,
            "suggestions": p.suggestions or [],
            "predicted_at": p.predicted_at.isoformat() if p.predicted_at else None,
        }
        for p in predictions
    ]


async def run_batch_prediction(
    db: AsyncSession, batch_id: uuid.UUID, semester: int
) -> list[dict]:
    """Run predictions for all students in a batch using aggregated academic data."""
    from app.ai.prediction.performance_predictor import predictor

    # Get all students in batch
    result = await db.execute(
        select(Student).where(Student.batch_id == batch_id)
    )
    students = result.scalars().all()

    predictions = []
    for student in students:
        # Gather features from DB
        features = await _gather_student_features(db, student.id, semester)
        pred = predictor.predict(features)
        pred["student_id"] = str(student.id)
        pred["semester"] = semester

        await save_prediction(db, student.id, semester, {**features, **pred})
        predictions.append(pred)

    return predictions


async def _gather_student_features(
    db: AsyncSession, student_id: uuid.UUID, semester: int
) -> dict:
    """Aggregate attendance and marks data for a student into prediction features."""
    # Attendance percentage
    sessions_q = await db.execute(
        select(func.count(AttendanceRecord.id)).where(
            AttendanceRecord.student_id == student_id
        )
    )
    total_classes = sessions_q.scalar() or 1

    present_q = await db.execute(
        select(func.count(AttendanceRecord.id)).where(
            AttendanceRecord.student_id == student_id,
            AttendanceRecord.status == "present",
        )
    )
    total_present = present_q.scalar() or 0
    attendance_pct = (total_present / total_classes) * 100

    # Previous SGPA from semester_results
    from app.models.academic import Student
    from sqlalchemy import text
    prev_gpa_q = await db.execute(
        text(
            "SELECT sgpa FROM semester_results WHERE student_id = :sid "
            "AND semester = :sem ORDER BY published_at DESC LIMIT 1"
        ),
        {"sid": str(student_id), "sem": max(semester - 1, 1)},
    )
    prev_gpa_row = prev_gpa_q.fetchone()
    prev_gpa = prev_gpa_row[0] if prev_gpa_row else 7.0

    return {
        "attendance_pct": round(attendance_pct, 2),
        "internal_avg": 65.0,    # Would aggregate from exam_results in production
        "assignment_avg": 70.0,  # Would aggregate from assignment_submissions
        "quiz_avg": 68.0,        # Would aggregate from quiz results
        "prev_gpa": float(prev_gpa),
        "participation": 6.0,
    }


async def get_batch_risk_report(db: AsyncSession, batch_id: uuid.UUID) -> dict:
    """Get risk distribution for a batch."""
    result = await db.execute(
        select(AIPrediction)
        .join(Student, AIPrediction.student_id == Student.id)
        .where(Student.batch_id == batch_id)
        .order_by(AIPrediction.failure_probability.desc())
    )
    predictions = result.scalars().all()

    risk_counts = {"low": 0, "medium": 0, "high": 0}
    high_risk_students = []

    for p in predictions:
        risk = p.risk_level or "low"
        risk_counts[risk] = risk_counts.get(risk, 0) + 1
        if risk == "high":
            high_risk_students.append({
                "student_id": str(p.student_id),
                "failure_probability": p.failure_probability,
                "predicted_grade": p.predicted_grade,
            })

    return {
        "batch_id": str(batch_id),
        "total_predictions": len(predictions),
        "risk_distribution": risk_counts,
        "high_risk_students": high_risk_students[:10],  # Top 10 at-risk
    }


async def build_training_dataframe(db: AsyncSession) -> pd.DataFrame:
    """Build a training dataframe from historical semester results."""
    result = await db.execute(
        select(
            AIPrediction.attendance_pct,
            AIPrediction.internal_avg,
            AIPrediction.assignment_avg,
            AIPrediction.quiz_avg,
            AIPrediction.prev_gpa,
            AIPrediction.participation,
            AIPrediction.predicted_grade,
        ).where(AIPrediction.predicted_grade.isnot(None))
    )
    rows = result.fetchall()
    if not rows:
        return pd.DataFrame()

    df = pd.DataFrame(rows, columns=[
        "attendance_pct", "internal_avg", "assignment_avg",
        "quiz_avg", "prev_gpa", "participation", "final_grade"
    ])
    return df.dropna()
