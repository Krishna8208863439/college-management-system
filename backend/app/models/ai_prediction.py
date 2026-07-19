"""ORM model for AI student performance predictions."""
import uuid
from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class AIPrediction(Base):
    __tablename__ = "ai_predictions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    student_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("students.id"), nullable=False
    )
    semester: Mapped[int] = mapped_column(Integer, nullable=False)
    academic_year_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("academic_years.id")
    )

    # ── Input Features ────────────────────────────────────────────────────────
    attendance_pct: Mapped[float | None] = mapped_column(Float)
    internal_avg: Mapped[float | None] = mapped_column(Float)
    assignment_avg: Mapped[float | None] = mapped_column(Float)
    quiz_avg: Mapped[float | None] = mapped_column(Float)
    prev_gpa: Mapped[float | None] = mapped_column(Float)
    participation: Mapped[float | None] = mapped_column(Float)

    # ── Predictions ──────────────────────────────────────────────────────────
    predicted_grade: Mapped[str | None] = mapped_column(String(5))  # A+, A, B, C, D, F
    failure_probability: Mapped[float | None] = mapped_column(Float)
    risk_level: Mapped[str | None] = mapped_column(String(10))  # low|medium|high
    predicted_sgpa: Mapped[float | None] = mapped_column(Float)

    # ── Model Info ────────────────────────────────────────────────────────────
    model_used: Mapped[str | None] = mapped_column(String(50))
    model_accuracy: Mapped[float | None] = mapped_column(Float)
    confidence_score: Mapped[float | None] = mapped_column(Float)

    # ── AI Outputs ────────────────────────────────────────────────────────────
    suggestions: Mapped[list | None] = mapped_column(JSONB)  # Array of suggestion strings
    teacher_notes: Mapped[str | None] = mapped_column(Text)

    predicted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    student: Mapped["Student"] = relationship("Student", back_populates="ai_predictions")
