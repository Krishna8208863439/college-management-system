# Database Schema — AI Smart College Management Ecosystem

## Overview

| Database | Engine | Purpose |
|----------|--------|---------|
| `college_erp` | PostgreSQL 15 | Core ERP data (relational) |
| `college_chat` | MongoDB 6 | Chat history, chatbot knowledge base |
| `college_cache` | Redis 7 | Sessions, cache, real-time queues |

---

## PostgreSQL Schema

### 1. Users & Authentication

```sql
-- Core user table (all roles share this)
CREATE TABLE users (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email           VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    role            VARCHAR(20) NOT NULL CHECK (role IN ('admin','teacher','student','parent')),
    is_active       BOOLEAN DEFAULT TRUE,
    is_verified     BOOLEAN DEFAULT FALSE,
    avatar_url      VARCHAR(500),
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE refresh_tokens (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id     UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash  VARCHAR(255) UNIQUE NOT NULL,
    expires_at  TIMESTAMPTZ NOT NULL,
    created_at  TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE audit_logs (
    id          BIGSERIAL PRIMARY KEY,
    user_id     UUID REFERENCES users(id),
    action      VARCHAR(100) NOT NULL,
    resource    VARCHAR(100),
    resource_id VARCHAR(100),
    ip_address  INET,
    user_agent  TEXT,
    details     JSONB,
    created_at  TIMESTAMPTZ DEFAULT NOW()
);
```

### 2. Academic Structure

```sql
CREATE TABLE departments (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code        VARCHAR(20) UNIQUE NOT NULL,   -- e.g. CSE, ECE
    name        VARCHAR(100) NOT NULL,
    hod_id      UUID REFERENCES users(id),
    description TEXT,
    is_active   BOOLEAN DEFAULT TRUE,
    created_at  TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE courses (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code            VARCHAR(20) UNIQUE NOT NULL,
    name            VARCHAR(200) NOT NULL,
    department_id   UUID NOT NULL REFERENCES departments(id),
    duration_years  INTEGER NOT NULL DEFAULT 4,
    total_semesters INTEGER NOT NULL DEFAULT 8,
    degree_type     VARCHAR(50),          -- B.Tech, M.Tech, etc.
    is_active       BOOLEAN DEFAULT TRUE,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE subjects (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code            VARCHAR(20) UNIQUE NOT NULL,
    name            VARCHAR(200) NOT NULL,
    course_id       UUID NOT NULL REFERENCES courses(id),
    semester        INTEGER NOT NULL,
    credits         INTEGER NOT NULL DEFAULT 3,
    subject_type    VARCHAR(20) DEFAULT 'theory',  -- theory, lab, project
    is_elective     BOOLEAN DEFAULT FALSE,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE academic_years (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    year_label  VARCHAR(20) NOT NULL,     -- e.g. 2024-25
    start_date  DATE NOT NULL,
    end_date    DATE NOT NULL,
    is_current  BOOLEAN DEFAULT FALSE
);

CREATE TABLE batches (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name            VARCHAR(50) NOT NULL,   -- e.g. CSE-A 2024
    course_id       UUID NOT NULL REFERENCES courses(id),
    academic_year_id UUID NOT NULL REFERENCES academic_years(id),
    current_semester INTEGER NOT NULL DEFAULT 1,
    section         VARCHAR(5),
    max_strength    INTEGER DEFAULT 60,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);
```

### 3. Students

```sql
CREATE TABLE students (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID UNIQUE NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    roll_number     VARCHAR(30) UNIQUE NOT NULL,
    batch_id        UUID REFERENCES batches(id),
    department_id   UUID REFERENCES departments(id),
    course_id       UUID REFERENCES courses(id),
    current_semester INTEGER DEFAULT 1,
    admission_date  DATE NOT NULL,
    dob             DATE,
    gender          VARCHAR(10),
    phone           VARCHAR(15),
    address         TEXT,
    guardian_name   VARCHAR(100),
    guardian_phone  VARCHAR(15),
    guardian_email  VARCHAR(255),
    blood_group     VARCHAR(5),
    category        VARCHAR(20),    -- General, OBC, SC, ST
    face_registered BOOLEAN DEFAULT FALSE,
    face_encoding   BYTEA,          -- Serialized face embedding
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE student_documents (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id  UUID NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    doc_type    VARCHAR(50) NOT NULL,  -- marksheet, certificate, photo
    file_url    VARCHAR(500) NOT NULL,
    verified    BOOLEAN DEFAULT FALSE,
    uploaded_at TIMESTAMPTZ DEFAULT NOW()
);
```

### 4. Teachers

```sql
CREATE TABLE teachers (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID UNIQUE NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    employee_id     VARCHAR(30) UNIQUE NOT NULL,
    department_id   UUID REFERENCES departments(id),
    designation     VARCHAR(100),
    qualification   VARCHAR(200),
    specialization  VARCHAR(200),
    experience_years INTEGER DEFAULT 0,
    phone           VARCHAR(15),
    joining_date    DATE,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE teacher_subjects (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    teacher_id  UUID NOT NULL REFERENCES teachers(id) ON DELETE CASCADE,
    subject_id  UUID NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
    batch_id    UUID REFERENCES batches(id),
    academic_year_id UUID REFERENCES academic_years(id),
    UNIQUE(teacher_id, subject_id, batch_id, academic_year_id)
);
```

### 5. Timetable

```sql
CREATE TABLE timetable_slots (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    batch_id    UUID NOT NULL REFERENCES batches(id),
    subject_id  UUID NOT NULL REFERENCES subjects(id),
    teacher_id  UUID NOT NULL REFERENCES teachers(id),
    day_of_week INTEGER NOT NULL CHECK (day_of_week BETWEEN 1 AND 7),
    start_time  TIME NOT NULL,
    end_time    TIME NOT NULL,
    room        VARCHAR(50),
    academic_year_id UUID REFERENCES academic_years(id),
    created_at  TIMESTAMPTZ DEFAULT NOW()
);
```

### 6. Attendance

```sql
CREATE TABLE attendance_sessions (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    subject_id      UUID NOT NULL REFERENCES subjects(id),
    teacher_id      UUID NOT NULL REFERENCES teachers(id),
    batch_id        UUID NOT NULL REFERENCES batches(id),
    session_date    DATE NOT NULL,
    start_time      TIME,
    end_time        TIME,
    session_type    VARCHAR(20) DEFAULT 'manual',  -- manual, face_recognition
    total_present   INTEGER DEFAULT 0,
    total_absent    INTEGER DEFAULT 0,
    is_finalized    BOOLEAN DEFAULT FALSE,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE attendance_records (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id      UUID NOT NULL REFERENCES attendance_sessions(id) ON DELETE CASCADE,
    student_id      UUID NOT NULL REFERENCES students(id),
    status          VARCHAR(10) NOT NULL CHECK (status IN ('present','absent','late','excused')),
    marked_by       VARCHAR(20) DEFAULT 'manual',  -- manual, face_ai
    confidence      FLOAT,                          -- face recognition confidence
    marked_at       TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(session_id, student_id)
);

CREATE TABLE face_recognition_logs (
    id              BIGSERIAL PRIMARY KEY,
    session_id      UUID REFERENCES attendance_sessions(id),
    captured_image  VARCHAR(500),
    detected_faces  INTEGER DEFAULT 0,
    recognized_ids  JSONB,
    unknown_count   INTEGER DEFAULT 0,
    processing_ms   INTEGER,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);
```

### 7. Examinations & Results

```sql
CREATE TABLE examinations (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name            VARCHAR(200) NOT NULL,
    exam_type       VARCHAR(30) NOT NULL,   -- internal, midterm, final, quiz
    subject_id      UUID NOT NULL REFERENCES subjects(id),
    batch_id        UUID NOT NULL REFERENCES batches(id),
    exam_date       DATE NOT NULL,
    start_time      TIME,
    end_time        TIME,
    venue           VARCHAR(100),
    total_marks     FLOAT NOT NULL DEFAULT 100,
    passing_marks   FLOAT NOT NULL DEFAULT 40,
    academic_year_id UUID REFERENCES academic_years(id),
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE exam_results (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    exam_id         UUID NOT NULL REFERENCES examinations(id),
    student_id      UUID NOT NULL REFERENCES students(id),
    marks_obtained  FLOAT,
    grade           VARCHAR(5),
    is_absent       BOOLEAN DEFAULT FALSE,
    is_published    BOOLEAN DEFAULT FALSE,
    remarks         TEXT,
    entered_by      UUID REFERENCES users(id),
    entered_at      TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(exam_id, student_id)
);

CREATE TABLE semester_results (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id  UUID NOT NULL REFERENCES students(id),
    semester    INTEGER NOT NULL,
    academic_year_id UUID REFERENCES academic_years(id),
    sgpa        FLOAT,
    cgpa        FLOAT,
    total_credits INTEGER,
    earned_credits INTEGER,
    result_status VARCHAR(20),  -- pass, fail, detained, withheld
    published_at TIMESTAMPTZ,
    UNIQUE(student_id, semester, academic_year_id)
);
```

### 8. Assignments

```sql
CREATE TABLE assignments (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title           VARCHAR(300) NOT NULL,
    description     TEXT,
    subject_id      UUID NOT NULL REFERENCES subjects(id),
    teacher_id      UUID NOT NULL REFERENCES teachers(id),
    batch_id        UUID NOT NULL REFERENCES batches(id),
    due_date        TIMESTAMPTZ NOT NULL,
    total_marks     FLOAT DEFAULT 10,
    file_url        VARCHAR(500),
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE assignment_submissions (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    assignment_id   UUID NOT NULL REFERENCES assignments(id),
    student_id      UUID NOT NULL REFERENCES students(id),
    submission_url  VARCHAR(500),
    submitted_at    TIMESTAMPTZ DEFAULT NOW(),
    marks_obtained  FLOAT,
    feedback        TEXT,
    graded_at       TIMESTAMPTZ,
    UNIQUE(assignment_id, student_id)
);
```

### 9. Fee Management

```sql
CREATE TABLE fee_structures (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    course_id       UUID NOT NULL REFERENCES courses(id),
    semester        INTEGER,
    academic_year_id UUID REFERENCES academic_years(id),
    tuition_fee     NUMERIC(10,2) DEFAULT 0,
    exam_fee        NUMERIC(10,2) DEFAULT 0,
    library_fee     NUMERIC(10,2) DEFAULT 0,
    hostel_fee      NUMERIC(10,2) DEFAULT 0,
    transport_fee   NUMERIC(10,2) DEFAULT 0,
    other_fee       NUMERIC(10,2) DEFAULT 0,
    total_fee       NUMERIC(10,2) GENERATED ALWAYS AS 
                    (tuition_fee + exam_fee + library_fee + hostel_fee + transport_fee + other_fee) STORED
);

CREATE TABLE fee_invoices (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    invoice_number  VARCHAR(50) UNIQUE NOT NULL,
    student_id      UUID NOT NULL REFERENCES students(id),
    fee_structure_id UUID REFERENCES fee_structures(id),
    amount_due      NUMERIC(10,2) NOT NULL,
    amount_paid     NUMERIC(10,2) DEFAULT 0,
    due_date        DATE NOT NULL,
    status          VARCHAR(20) DEFAULT 'pending',  -- pending, partial, paid, overdue
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE fee_transactions (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    invoice_id      UUID NOT NULL REFERENCES fee_invoices(id),
    amount          NUMERIC(10,2) NOT NULL,
    payment_method  VARCHAR(30),    -- cash, online, dd
    transaction_id  VARCHAR(100),   -- gateway transaction ID
    gateway         VARCHAR(30),    -- razorpay, stripe
    payment_date    TIMESTAMPTZ DEFAULT NOW(),
    receipt_url     VARCHAR(500),
    status          VARCHAR(20) DEFAULT 'success'
);
```

### 10. Library

```sql
CREATE TABLE books (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    isbn        VARCHAR(20) UNIQUE,
    title       VARCHAR(300) NOT NULL,
    author      VARCHAR(200),
    publisher   VARCHAR(200),
    edition     VARCHAR(50),
    category    VARCHAR(100),
    total_copies INTEGER DEFAULT 1,
    available_copies INTEGER DEFAULT 1,
    location    VARCHAR(100),    -- shelf/rack location
    cover_url   VARCHAR(500),
    added_at    TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE book_issues (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    book_id     UUID NOT NULL REFERENCES books(id),
    student_id  UUID NOT NULL REFERENCES students(id),
    issued_date DATE NOT NULL DEFAULT CURRENT_DATE,
    due_date    DATE NOT NULL,
    returned_date DATE,
    late_fee    NUMERIC(6,2) DEFAULT 0,
    status      VARCHAR(20) DEFAULT 'issued',   -- issued, returned, lost
    issued_by   UUID REFERENCES users(id)
);
```

### 11. Hostel & Transport

```sql
CREATE TABLE hostel_rooms (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    room_number VARCHAR(20) UNIQUE NOT NULL,
    floor       INTEGER,
    block       VARCHAR(10),
    capacity    INTEGER NOT NULL DEFAULT 2,
    occupied    INTEGER DEFAULT 0,
    room_type   VARCHAR(20),    -- single, double, triple
    monthly_fee NUMERIC(8,2)
);

CREATE TABLE hostel_allocations (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id  UUID NOT NULL REFERENCES students(id),
    room_id     UUID NOT NULL REFERENCES hostel_rooms(id),
    check_in    DATE NOT NULL,
    check_out   DATE,
    is_active   BOOLEAN DEFAULT TRUE,
    UNIQUE(student_id, room_id)
);

CREATE TABLE transport_routes (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    route_number VARCHAR(20) UNIQUE NOT NULL,
    route_name  VARCHAR(100) NOT NULL,
    stops       JSONB,          -- array of stop names and times
    vehicle_number VARCHAR(20),
    driver_name VARCHAR(100),
    driver_phone VARCHAR(15),
    capacity    INTEGER,
    monthly_fee NUMERIC(8,2)
);

CREATE TABLE transport_allocations (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id  UUID NOT NULL REFERENCES students(id),
    route_id    UUID NOT NULL REFERENCES transport_routes(id),
    pickup_stop VARCHAR(100),
    allocated_date DATE NOT NULL,
    is_active   BOOLEAN DEFAULT TRUE
);
```

### 12. Placements

```sql
CREATE TABLE placement_drives (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    company_name    VARCHAR(200) NOT NULL,
    company_logo    VARCHAR(500),
    job_role        VARCHAR(200) NOT NULL,
    job_description TEXT,
    package_lpa     FLOAT,
    min_cgpa        FLOAT DEFAULT 6.0,
    eligible_departments JSONB,    -- array of department IDs
    eligible_batches JSONB,
    application_deadline DATE,
    drive_date      DATE,
    venue           VARCHAR(200),
    process_details TEXT,
    status          VARCHAR(20) DEFAULT 'upcoming',  -- upcoming, ongoing, completed
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE placement_applications (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    drive_id    UUID NOT NULL REFERENCES placement_drives(id),
    student_id  UUID NOT NULL REFERENCES students(id),
    status      VARCHAR(30) DEFAULT 'applied',  -- applied, shortlisted, selected, rejected
    applied_at  TIMESTAMPTZ DEFAULT NOW(),
    remarks     TEXT,
    UNIQUE(drive_id, student_id)
);
```

### 13. Notices & Events

```sql
CREATE TABLE notices (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title       VARCHAR(300) NOT NULL,
    content     TEXT NOT NULL,
    category    VARCHAR(50),    -- academic, exam, general, urgent
    target_role VARCHAR(20),    -- all, student, teacher, admin
    target_dept UUID REFERENCES departments(id),
    attachment_url VARCHAR(500),
    is_pinned   BOOLEAN DEFAULT FALSE,
    published_at TIMESTAMPTZ DEFAULT NOW(),
    expires_at  TIMESTAMPTZ,
    created_by  UUID REFERENCES users(id)
);

CREATE TABLE events (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title       VARCHAR(300) NOT NULL,
    description TEXT,
    event_date  DATE NOT NULL,
    end_date    DATE,
    venue       VARCHAR(200),
    event_type  VARCHAR(50),    -- cultural, technical, sports, seminar
    banner_url  VARCHAR(500),
    registration_link VARCHAR(500),
    created_by  UUID REFERENCES users(id),
    created_at  TIMESTAMPTZ DEFAULT NOW()
);
```

### 14. Complaints & Feedback

```sql
CREATE TABLE complaints (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id     UUID NOT NULL REFERENCES users(id),
    category    VARCHAR(50) NOT NULL,    -- academic, hostel, transport, other
    subject     VARCHAR(300) NOT NULL,
    description TEXT NOT NULL,
    priority    VARCHAR(10) DEFAULT 'medium',   -- low, medium, high
    status      VARCHAR(20) DEFAULT 'open',     -- open, in_progress, resolved, closed
    assigned_to UUID REFERENCES users(id),
    resolution  TEXT,
    created_at  TIMESTAMPTZ DEFAULT NOW(),
    resolved_at TIMESTAMPTZ
);

CREATE TABLE feedback (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id     UUID NOT NULL REFERENCES users(id),
    target_type VARCHAR(30),    -- teacher, course, facility
    target_id   UUID,
    rating      INTEGER CHECK (rating BETWEEN 1 AND 5),
    comment     TEXT,
    is_anonymous BOOLEAN DEFAULT FALSE,
    created_at  TIMESTAMPTZ DEFAULT NOW()
);
```

### 15. AI Predictions

```sql
CREATE TABLE ai_predictions (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id      UUID NOT NULL REFERENCES students(id),
    semester        INTEGER NOT NULL,
    academic_year_id UUID REFERENCES academic_years(id),
    
    -- Input features
    attendance_pct  FLOAT,
    internal_avg    FLOAT,
    assignment_avg  FLOAT,
    quiz_avg        FLOAT,
    prev_gpa        FLOAT,
    participation   FLOAT,
    
    -- Predictions
    predicted_grade VARCHAR(5),
    failure_probability FLOAT,
    risk_level      VARCHAR(10),    -- low, medium, high
    predicted_sgpa  FLOAT,
    
    -- Model details
    model_used      VARCHAR(50),
    model_accuracy  FLOAT,
    confidence_score FLOAT,
    
    -- AI outputs
    suggestions     JSONB,          -- array of improvement suggestions
    teacher_notes   TEXT,
    
    predicted_at    TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(student_id, semester, academic_year_id)
);
```

---

## MongoDB Collections

### `chat_sessions`
```json
{
  "_id": "ObjectId",
  "session_id": "uuid",
  "user_id": "uuid or null (for guests)",
  "user_type": "student | teacher | guest",
  "language": "en",
  "started_at": "ISODate",
  "last_active": "ISODate",
  "messages": [
    {
      "role": "user | assistant",
      "content": "string",
      "timestamp": "ISODate",
      "voice_input": false,
      "intent": "string",
      "confidence": 0.95
    }
  ]
}
```

### `knowledge_base`
```json
{
  "_id": "ObjectId",
  "category": "admissions | fees | courses | ...",
  "question": "What is the admission process?",
  "answer": "The admission process involves...",
  "keywords": ["admission", "apply", "entrance"],
  "embedding": [0.1, 0.2, ...],
  "last_updated": "ISODate"
}
```

### `notifications`
```json
{
  "_id": "ObjectId",
  "user_id": "uuid",
  "type": "attendance | fee | result | general",
  "title": "string",
  "body": "string",
  "is_read": false,
  "created_at": "ISODate"
}
```

---

## Redis Keys

| Key Pattern | Type | TTL | Purpose |
|-------------|------|-----|---------|
| `session:{user_id}` | Hash | 24h | User session data |
| `attendance:live:{session_id}` | Hash | 2h | Live attendance state |
| `face:cooldown:{student_id}` | String | 5min | Prevent duplicate marking |
| `rate:{user_id}` | Counter | 1min | API rate limiting |
| `cache:dashboard:{user_id}` | JSON | 5min | Dashboard data cache |
| `otp:{email}` | String | 10min | Email OTP |

---

## Key Indexes

```sql
-- Performance-critical indexes
CREATE INDEX idx_attendance_records_session ON attendance_records(session_id);
CREATE INDEX idx_attendance_records_student ON attendance_records(student_id);
CREATE INDEX idx_exam_results_student ON exam_results(student_id);
CREATE INDEX idx_students_batch ON students(batch_id);
CREATE INDEX idx_students_roll ON students(roll_number);
CREATE INDEX idx_audit_logs_user ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_created ON audit_logs(created_at DESC);
CREATE INDEX idx_fee_invoices_student ON fee_invoices(student_id);
CREATE INDEX idx_notices_published ON notices(published_at DESC);
```
