"""
Import all ORM models here so SQLAlchemy's metadata is complete
when create_all() is called at startup.
"""
from app.models.user import AuditLog, RefreshToken, User  # noqa: F401
from app.models.academic import (  # noqa: F401
    AcademicYear, Batch, Course, Department, Student, Subject, Teacher, TeacherSubject
)
from app.models.attendance import (  # noqa: F401
    AttendanceRecord, AttendanceSession, FaceRecognitionLog
)
from app.models.ai_prediction import AIPrediction  # noqa: F401
