"""Initial schema — all tables.

Revision ID: 001
Revises: 
Create Date: 2024-01-01 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Extensions
    op.execute('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"')
    op.execute('CREATE EXTENSION IF NOT EXISTS "pgcrypto"')

    # ── users ────────────────────────────────────────────────────────────────
    op.create_table('users',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('email', sa.String(255), nullable=False, unique=True),
        sa.Column('hashed_password', sa.String(255), nullable=False),
        sa.Column('role', sa.String(20), nullable=False),
        sa.Column('is_active', sa.Boolean(), server_default='true'),
        sa.Column('is_verified', sa.Boolean(), server_default='false'),
        sa.Column('avatar_url', sa.String(500)),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )

    # ── refresh_tokens ───────────────────────────────────────────────────────
    op.create_table('refresh_tokens',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('token_hash', sa.String(255), nullable=False, unique=True),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )

    # ── audit_logs ───────────────────────────────────────────────────────────
    op.create_table('audit_logs',
        sa.Column('id', sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('users.id')),
        sa.Column('action', sa.String(100), nullable=False),
        sa.Column('resource', sa.String(100)),
        sa.Column('resource_id', sa.String(100)),
        sa.Column('ip_address', sa.String(50)),
        sa.Column('user_agent', sa.Text()),
        sa.Column('details', postgresql.JSONB()),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )

    # ── departments ──────────────────────────────────────────────────────────
    op.create_table('departments',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('code', sa.String(20), nullable=False, unique=True),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('hod_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id')),
        sa.Column('description', sa.Text()),
        sa.Column('is_active', sa.Boolean(), server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )

    # ── academic_years ───────────────────────────────────────────────────────
    op.create_table('academic_years',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('year_label', sa.String(20), nullable=False),
        sa.Column('start_date', sa.Date(), nullable=False),
        sa.Column('end_date', sa.Date(), nullable=False),
        sa.Column('is_current', sa.Boolean(), server_default='false'),
    )

    # ── courses ──────────────────────────────────────────────────────────────
    op.create_table('courses',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('code', sa.String(20), nullable=False, unique=True),
        sa.Column('name', sa.String(200), nullable=False),
        sa.Column('department_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('departments.id'), nullable=False),
        sa.Column('duration_years', sa.Integer(), server_default='4'),
        sa.Column('total_semesters', sa.Integer(), server_default='8'),
        sa.Column('degree_type', sa.String(50)),
        sa.Column('is_active', sa.Boolean(), server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )

    # ── subjects ─────────────────────────────────────────────────────────────
    op.create_table('subjects',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('code', sa.String(20), nullable=False, unique=True),
        sa.Column('name', sa.String(200), nullable=False),
        sa.Column('course_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('courses.id'), nullable=False),
        sa.Column('semester', sa.Integer(), nullable=False),
        sa.Column('credits', sa.Integer(), server_default='3'),
        sa.Column('subject_type', sa.String(20), server_default='theory'),
        sa.Column('is_elective', sa.Boolean(), server_default='false'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )

    # ── batches ──────────────────────────────────────────────────────────────
    op.create_table('batches',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('name', sa.String(50), nullable=False),
        sa.Column('course_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('courses.id'), nullable=False),
        sa.Column('academic_year_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('academic_years.id'), nullable=False),
        sa.Column('current_semester', sa.Integer(), server_default='1'),
        sa.Column('section', sa.String(5)),
        sa.Column('max_strength', sa.Integer(), server_default='60'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )

    # ── students ─────────────────────────────────────────────────────────────
    op.create_table('students',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('users.id', ondelete='CASCADE'), unique=True, nullable=False),
        sa.Column('roll_number', sa.String(30), nullable=False, unique=True),
        sa.Column('batch_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('batches.id')),
        sa.Column('department_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('departments.id')),
        sa.Column('course_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('courses.id')),
        sa.Column('current_semester', sa.Integer(), server_default='1'),
        sa.Column('admission_date', sa.Date(), nullable=False),
        sa.Column('dob', sa.Date()),
        sa.Column('gender', sa.String(10)),
        sa.Column('phone', sa.String(15)),
        sa.Column('address', sa.Text()),
        sa.Column('guardian_name', sa.String(100)),
        sa.Column('guardian_phone', sa.String(15)),
        sa.Column('guardian_email', sa.String(255)),
        sa.Column('blood_group', sa.String(5)),
        sa.Column('category', sa.String(20)),
        sa.Column('face_registered', sa.Boolean(), server_default='false'),
        sa.Column('face_encoding', sa.LargeBinary()),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )

    # ── teachers ─────────────────────────────────────────────────────────────
    op.create_table('teachers',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('users.id', ondelete='CASCADE'), unique=True, nullable=False),
        sa.Column('employee_id', sa.String(30), nullable=False, unique=True),
        sa.Column('department_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('departments.id')),
        sa.Column('designation', sa.String(100)),
        sa.Column('qualification', sa.String(200)),
        sa.Column('specialization', sa.String(200)),
        sa.Column('experience_years', sa.Integer(), server_default='0'),
        sa.Column('phone', sa.String(15)),
        sa.Column('joining_date', sa.Date()),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )

    # ── teacher_subjects ─────────────────────────────────────────────────────
    op.create_table('teacher_subjects',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('teacher_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('teachers.id', ondelete='CASCADE'), nullable=False),
        sa.Column('subject_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('subjects.id', ondelete='CASCADE'), nullable=False),
        sa.Column('batch_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('batches.id')),
        sa.Column('academic_year_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('academic_years.id')),
        sa.UniqueConstraint('teacher_id', 'subject_id', 'batch_id', 'academic_year_id',
                            name='uq_teacher_subject_batch_year'),
    )

    # ── timetable_slots ──────────────────────────────────────────────────────
    op.create_table('timetable_slots',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('batch_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('batches.id'), nullable=False),
        sa.Column('subject_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('subjects.id'), nullable=False),
        sa.Column('teacher_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('teachers.id'), nullable=False),
        sa.Column('day_of_week', sa.Integer(), nullable=False),
        sa.Column('start_time', sa.Time(), nullable=False),
        sa.Column('end_time', sa.Time(), nullable=False),
        sa.Column('room', sa.String(50)),
        sa.Column('academic_year_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('academic_years.id')),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )

    # ── attendance_sessions ──────────────────────────────────────────────────
    op.create_table('attendance_sessions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('subject_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('subjects.id'), nullable=False),
        sa.Column('teacher_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('teachers.id'), nullable=False),
        sa.Column('batch_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('batches.id'), nullable=False),
        sa.Column('session_date', sa.Date(), nullable=False),
        sa.Column('start_time', sa.Time()),
        sa.Column('end_time', sa.Time()),
        sa.Column('session_type', sa.String(20), server_default='manual'),
        sa.Column('total_present', sa.Integer(), server_default='0'),
        sa.Column('total_absent', sa.Integer(), server_default='0'),
        sa.Column('is_finalized', sa.Boolean(), server_default='false'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )

    # ── attendance_records ───────────────────────────────────────────────────
    op.create_table('attendance_records',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('session_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('attendance_sessions.id', ondelete='CASCADE'), nullable=False),
        sa.Column('student_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('students.id'), nullable=False),
        sa.Column('status', sa.String(10), nullable=False),
        sa.Column('marked_by', sa.String(20), server_default='manual'),
        sa.Column('confidence', sa.Float()),
        sa.Column('marked_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.UniqueConstraint('session_id', 'student_id', name='uq_attendance_session_student'),
    )

    # ── face_recognition_logs ────────────────────────────────────────────────
    op.create_table('face_recognition_logs',
        sa.Column('id', sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column('session_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('attendance_sessions.id')),
        sa.Column('captured_image', sa.String(500)),
        sa.Column('detected_faces', sa.Integer(), server_default='0'),
        sa.Column('recognized_ids', postgresql.JSONB()),
        sa.Column('unknown_count', sa.Integer(), server_default='0'),
        sa.Column('processing_ms', sa.Integer()),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )

    # ── examinations ─────────────────────────────────────────────────────────
    op.create_table('examinations',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('name', sa.String(200), nullable=False),
        sa.Column('exam_type', sa.String(30), nullable=False),
        sa.Column('subject_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('subjects.id'), nullable=False),
        sa.Column('batch_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('batches.id'), nullable=False),
        sa.Column('exam_date', sa.Date(), nullable=False),
        sa.Column('start_time', sa.Time()),
        sa.Column('end_time', sa.Time()),
        sa.Column('venue', sa.String(100)),
        sa.Column('total_marks', sa.Float(), server_default='100'),
        sa.Column('passing_marks', sa.Float(), server_default='40'),
        sa.Column('academic_year_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('academic_years.id')),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )

    # ── exam_results ─────────────────────────────────────────────────────────
    op.create_table('exam_results',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('exam_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('examinations.id'), nullable=False),
        sa.Column('student_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('students.id'), nullable=False),
        sa.Column('marks_obtained', sa.Float()),
        sa.Column('grade', sa.String(5)),
        sa.Column('is_absent', sa.Boolean(), server_default='false'),
        sa.Column('is_published', sa.Boolean(), server_default='false'),
        sa.Column('remarks', sa.Text()),
        sa.Column('entered_by', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id')),
        sa.Column('entered_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.UniqueConstraint('exam_id', 'student_id', name='uq_exam_result_student'),
    )

    # ── semester_results ─────────────────────────────────────────────────────
    op.create_table('semester_results',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('student_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('students.id'), nullable=False),
        sa.Column('semester', sa.Integer(), nullable=False),
        sa.Column('academic_year_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('academic_years.id')),
        sa.Column('sgpa', sa.Float()),
        sa.Column('cgpa', sa.Float()),
        sa.Column('total_credits', sa.Integer()),
        sa.Column('earned_credits', sa.Integer()),
        sa.Column('result_status', sa.String(20)),
        sa.Column('published_at', sa.DateTime(timezone=True)),
        sa.UniqueConstraint('student_id', 'semester', 'academic_year_id',
                            name='uq_semester_result'),
    )

    # ── assignments ──────────────────────────────────────────────────────────
    op.create_table('assignments',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('title', sa.String(300), nullable=False),
        sa.Column('description', sa.Text()),
        sa.Column('subject_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('subjects.id')),
        sa.Column('teacher_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('teachers.id')),
        sa.Column('batch_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('batches.id')),
        sa.Column('due_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('total_marks', sa.Float(), server_default='10'),
        sa.Column('file_url', sa.String(500)),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )

    op.create_table('assignment_submissions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('assignment_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('assignments.id'), nullable=False),
        sa.Column('student_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('students.id'), nullable=False),
        sa.Column('submission_url', sa.String(500)),
        sa.Column('submitted_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.Column('marks_obtained', sa.Float()),
        sa.Column('feedback', sa.Text()),
        sa.Column('graded_at', sa.DateTime(timezone=True)),
        sa.UniqueConstraint('assignment_id', 'student_id', name='uq_assignment_submission'),
    )

    # ── fee_structures ───────────────────────────────────────────────────────
    op.create_table('fee_structures',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('course_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('courses.id'), nullable=False),
        sa.Column('semester', sa.Integer()),
        sa.Column('academic_year_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('academic_years.id')),
        sa.Column('tuition_fee', sa.Numeric(10, 2), server_default='0'),
        sa.Column('exam_fee', sa.Numeric(10, 2), server_default='0'),
        sa.Column('library_fee', sa.Numeric(10, 2), server_default='0'),
        sa.Column('hostel_fee', sa.Numeric(10, 2), server_default='0'),
        sa.Column('transport_fee', sa.Numeric(10, 2), server_default='0'),
        sa.Column('other_fee', sa.Numeric(10, 2), server_default='0'),
    )

    op.execute("""
        ALTER TABLE fee_structures
        ADD COLUMN total_fee NUMERIC(10,2)
        GENERATED ALWAYS AS
        (tuition_fee + exam_fee + library_fee + hostel_fee + transport_fee + other_fee)
        STORED
    """)

    # ── fee_invoices ─────────────────────────────────────────────────────────
    op.create_table('fee_invoices',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('invoice_number', sa.String(50), nullable=False, unique=True),
        sa.Column('student_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('students.id'), nullable=False),
        sa.Column('fee_structure_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('fee_structures.id')),
        sa.Column('amount_due', sa.Numeric(10, 2), nullable=False),
        sa.Column('amount_paid', sa.Numeric(10, 2), server_default='0'),
        sa.Column('due_date', sa.Date(), nullable=False),
        sa.Column('status', sa.String(20), server_default='pending'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )

    op.create_table('fee_transactions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('invoice_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('fee_invoices.id'), nullable=False),
        sa.Column('amount', sa.Numeric(10, 2), nullable=False),
        sa.Column('payment_method', sa.String(30)),
        sa.Column('transaction_id', sa.String(100)),
        sa.Column('gateway', sa.String(30)),
        sa.Column('payment_date', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.Column('receipt_url', sa.String(500)),
        sa.Column('status', sa.String(20), server_default='success'),
    )

    # ── books ────────────────────────────────────────────────────────────────
    op.create_table('books',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('isbn', sa.String(20), unique=True),
        sa.Column('title', sa.String(300), nullable=False),
        sa.Column('author', sa.String(200)),
        sa.Column('publisher', sa.String(200)),
        sa.Column('edition', sa.String(50)),
        sa.Column('category', sa.String(100)),
        sa.Column('total_copies', sa.Integer(), server_default='1'),
        sa.Column('available_copies', sa.Integer(), server_default='1'),
        sa.Column('location', sa.String(100)),
        sa.Column('cover_url', sa.String(500)),
        sa.Column('added_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )

    op.create_table('book_issues',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('book_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('books.id'), nullable=False),
        sa.Column('student_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('students.id'), nullable=False),
        sa.Column('issued_date', sa.Date(), nullable=False,
                  server_default=sa.text('CURRENT_DATE')),
        sa.Column('due_date', sa.Date(), nullable=False),
        sa.Column('returned_date', sa.Date()),
        sa.Column('late_fee', sa.Numeric(6, 2), server_default='0'),
        sa.Column('status', sa.String(20), server_default='issued'),
        sa.Column('issued_by', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id')),
    )

    # ── hostel ───────────────────────────────────────────────────────────────
    op.create_table('hostel_rooms',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('room_number', sa.String(20), unique=True, nullable=False),
        sa.Column('floor', sa.Integer()),
        sa.Column('block', sa.String(10)),
        sa.Column('capacity', sa.Integer(), nullable=False, server_default='2'),
        sa.Column('occupied', sa.Integer(), server_default='0'),
        sa.Column('room_type', sa.String(20)),
        sa.Column('monthly_fee', sa.Numeric(8, 2)),
    )

    op.create_table('hostel_allocations',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('student_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('students.id'), nullable=False),
        sa.Column('room_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('hostel_rooms.id'), nullable=False),
        sa.Column('check_in', sa.Date(), nullable=False),
        sa.Column('check_out', sa.Date()),
        sa.Column('is_active', sa.Boolean(), server_default='true'),
        sa.UniqueConstraint('student_id', 'room_id', name='uq_hostel_allocation'),
    )

    # ── transport ────────────────────────────────────────────────────────────
    op.create_table('transport_routes',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('route_number', sa.String(20), unique=True, nullable=False),
        sa.Column('route_name', sa.String(100), nullable=False),
        sa.Column('stops', postgresql.JSONB()),
        sa.Column('vehicle_number', sa.String(20)),
        sa.Column('driver_name', sa.String(100)),
        sa.Column('driver_phone', sa.String(15)),
        sa.Column('capacity', sa.Integer()),
        sa.Column('monthly_fee', sa.Numeric(8, 2)),
    )

    op.create_table('transport_allocations',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('student_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('students.id'), nullable=False),
        sa.Column('route_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('transport_routes.id'), nullable=False),
        sa.Column('pickup_stop', sa.String(100)),
        sa.Column('allocated_date', sa.Date(), nullable=False),
        sa.Column('is_active', sa.Boolean(), server_default='true'),
    )

    # ── notices & events ─────────────────────────────────────────────────────
    op.create_table('notices',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('title', sa.String(300), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('category', sa.String(50)),
        sa.Column('target_role', sa.String(20)),
        sa.Column('target_dept', postgresql.UUID(as_uuid=True), sa.ForeignKey('departments.id')),
        sa.Column('attachment_url', sa.String(500)),
        sa.Column('is_pinned', sa.Boolean(), server_default='false'),
        sa.Column('published_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.Column('expires_at', sa.DateTime(timezone=True)),
        sa.Column('created_by', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id')),
    )

    op.create_table('events',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('title', sa.String(300), nullable=False),
        sa.Column('description', sa.Text()),
        sa.Column('event_date', sa.Date(), nullable=False),
        sa.Column('end_date', sa.Date()),
        sa.Column('venue', sa.String(200)),
        sa.Column('event_type', sa.String(50)),
        sa.Column('banner_url', sa.String(500)),
        sa.Column('registration_link', sa.String(500)),
        sa.Column('created_by', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id')),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )

    # ── complaints & feedback ────────────────────────────────────────────────
    op.create_table('complaints',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('users.id'), nullable=False),
        sa.Column('category', sa.String(50), nullable=False),
        sa.Column('subject', sa.String(300), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('priority', sa.String(10), server_default='medium'),
        sa.Column('status', sa.String(20), server_default='open'),
        sa.Column('assigned_to', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id')),
        sa.Column('resolution', sa.Text()),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.Column('resolved_at', sa.DateTime(timezone=True)),
    )

    op.create_table('feedback',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('users.id'), nullable=False),
        sa.Column('target_type', sa.String(30)),
        sa.Column('target_id', postgresql.UUID(as_uuid=True)),
        sa.Column('rating', sa.Integer()),
        sa.Column('comment', sa.Text()),
        sa.Column('is_anonymous', sa.Boolean(), server_default='false'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )

    # ── placement ────────────────────────────────────────────────────────────
    op.create_table('placement_drives',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('company_name', sa.String(200), nullable=False),
        sa.Column('company_logo', sa.String(500)),
        sa.Column('job_role', sa.String(200), nullable=False),
        sa.Column('job_description', sa.Text()),
        sa.Column('package_lpa', sa.Float()),
        sa.Column('min_cgpa', sa.Float(), server_default='6.0'),
        sa.Column('eligible_departments', postgresql.JSONB()),
        sa.Column('eligible_batches', postgresql.JSONB()),
        sa.Column('application_deadline', sa.Date()),
        sa.Column('drive_date', sa.Date()),
        sa.Column('venue', sa.String(200)),
        sa.Column('process_details', sa.Text()),
        sa.Column('status', sa.String(20), server_default='upcoming'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )

    op.create_table('placement_applications',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('drive_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('placement_drives.id'), nullable=False),
        sa.Column('student_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('students.id'), nullable=False),
        sa.Column('status', sa.String(30), server_default='applied'),
        sa.Column('applied_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.Column('remarks', sa.Text()),
        sa.UniqueConstraint('drive_id', 'student_id', name='uq_placement_application'),
    )

    # ── ai_predictions ───────────────────────────────────────────────────────
    op.create_table('ai_predictions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('gen_random_uuid()')),
        sa.Column('student_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('students.id'), nullable=False),
        sa.Column('semester', sa.Integer(), nullable=False),
        sa.Column('academic_year_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('academic_years.id')),
        sa.Column('attendance_pct', sa.Float()),
        sa.Column('internal_avg', sa.Float()),
        sa.Column('assignment_avg', sa.Float()),
        sa.Column('quiz_avg', sa.Float()),
        sa.Column('prev_gpa', sa.Float()),
        sa.Column('participation', sa.Float()),
        sa.Column('predicted_grade', sa.String(5)),
        sa.Column('failure_probability', sa.Float()),
        sa.Column('risk_level', sa.String(10)),
        sa.Column('predicted_sgpa', sa.Float()),
        sa.Column('model_used', sa.String(50)),
        sa.Column('model_accuracy', sa.Float()),
        sa.Column('confidence_score', sa.Float()),
        sa.Column('suggestions', postgresql.JSONB()),
        sa.Column('teacher_notes', sa.Text()),
        sa.Column('predicted_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.UniqueConstraint('student_id', 'semester', 'academic_year_id',
                            name='uq_ai_prediction'),
    )

    # ── Performance Indexes ──────────────────────────────────────────────────
    op.create_index('idx_attendance_records_session', 'attendance_records', ['session_id'])
    op.create_index('idx_attendance_records_student', 'attendance_records', ['student_id'])
    op.create_index('idx_exam_results_student', 'exam_results', ['student_id'])
    op.create_index('idx_students_batch', 'students', ['batch_id'])
    op.create_index('idx_students_roll', 'students', ['roll_number'])
    op.create_index('idx_audit_logs_user', 'audit_logs', ['user_id'])
    op.create_index('idx_fee_invoices_student', 'fee_invoices', ['student_id'])
    op.create_index('idx_ai_predictions_student', 'ai_predictions', ['student_id'])


def downgrade() -> None:
    tables = [
        'ai_predictions', 'placement_applications', 'placement_drives',
        'feedback', 'complaints', 'events', 'notices',
        'transport_allocations', 'transport_routes',
        'hostel_allocations', 'hostel_rooms',
        'fee_transactions', 'fee_invoices', 'fee_structures',
        'book_issues', 'books',
        'semester_results', 'exam_results', 'examinations',
        'assignment_submissions', 'assignments',
        'face_recognition_logs', 'attendance_records', 'attendance_sessions',
        'timetable_slots', 'teacher_subjects', 'teachers',
        'students', 'batches', 'subjects', 'courses',
        'academic_years', 'departments',
        'audit_logs', 'refresh_tokens', 'users',
    ]
    for table in tables:
        op.drop_table(table)
