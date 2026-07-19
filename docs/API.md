# REST API Documentation
## AI Smart College Management Ecosystem
### Base URL: `http://localhost:8000/api/v1`

---

## Authentication

All protected endpoints require a JWT Bearer token in the `Authorization` header:
```
Authorization: Bearer <access_token>
```

### Endpoints

#### POST `/auth/register`
Register a new user account.

**Request Body:**
```json
{
  "email": "user@college.edu",
  "password": "SecureP@ss123",
  "role": "student",
  "full_name": "John Doe"
}
```

**Response `201`:**
```json
{ "message": "Registration successful.", "user_id": "uuid" }
```

---

#### POST `/auth/login`
Login with email and password (OAuth2 password flow).

**Request:** `application/x-www-form-urlencoded`
```
username=user@college.edu&password=SecureP@ss123
```

**Response `200`:**
```json
{
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "token_type": "bearer",
  "role": "student",
  "user_id": "uuid",
  "email": "user@college.edu"
}
```

**Errors:** `401` Invalid credentials | `403` Account disabled

---

#### POST `/auth/refresh`
Exchange a refresh token for a new access token.

**Request Body:**
```json
{ "refresh_token": "eyJ..." }
```

**Response `200`:** Same as login response.

---

#### POST `/auth/logout`
Invalidate all refresh tokens. Requires authentication.

**Response `200`:** `{ "message": "Logged out successfully." }`

---

#### GET `/auth/me`
Get current authenticated user info.

**Response `200`:**
```json
{
  "id": "uuid",
  "email": "user@college.edu",
  "role": "student",
  "is_verified": true,
  "avatar_url": null
}
```

---

## Students

#### GET `/students`
List students with pagination and filtering.

**Query Params:** `department_id`, `batch_id`, `search`, `page`, `limit`

**Required Role:** `admin`, `teacher`

**Response `200`:**
```json
{
  "items": [{ "id": "uuid", "roll_number": "CS21001", "email": "...", ... }],
  "total": 250,
  "page": 1,
  "limit": 20,
  "total_pages": 13
}
```

---

#### POST `/students`
Create a new student profile.

**Required Role:** `admin`

**Request Body:**
```json
{
  "email": "student@college.edu",
  "password": "Student@123",
  "roll_number": "CS21001",
  "full_name": "Aarav Sharma",
  "department_id": "uuid",
  "course_id": "uuid",
  "batch_id": "uuid",
  "phone": "9876543210",
  "guardian_name": "Parent Name",
  "guardian_email": "parent@gmail.com",
  "gender": "Male",
  "category": "General"
}
```

---

#### GET `/students/{student_id}`
Get full student profile.

---

#### PATCH `/students/{student_id}`
Update student profile fields.

---

#### POST `/students/{student_id}/avatar`
Upload student profile photo. **Content-Type:** `multipart/form-data`

---

## Attendance

#### POST `/attendance/sessions`
Create a new attendance session.

**Required Role:** `teacher`, `admin`

**Request Body:**
```json
{
  "subject_id": "uuid",
  "batch_id": "uuid",
  "session_date": "2024-08-01",
  "session_type": "manual"
}
```

**Response:** `{ "session_id": "uuid", "message": "Session created." }`

---

#### POST `/attendance/mark`
Bulk mark attendance for a session.

**Request Body:**
```json
{
  "session_id": "uuid",
  "records": [
    { "student_id": "uuid", "status": "present" },
    { "student_id": "uuid", "status": "absent" }
  ]
}
```

**Status values:** `present` | `absent` | `late` | `excused`

---

#### GET `/attendance/students/{student_id}/summary`
Get attendance summary for a student.

**Query Params:** `subject_id` (optional)

**Response:**
```json
{
  "student_id": "uuid",
  "total_classes": 45,
  "total_present": 38,
  "total_absent": 7,
  "percentage": 84.4,
  "is_eligible": true
}
```

---

#### GET `/attendance/batch/{batch_id}/report`
Full attendance report for a batch.

**Query Params:** `subject_id`, `start_date`, `end_date`

---

#### GET `/attendance/students/{student_id}/report/pdf`
Download PDF attendance report.

**Response:** Binary PDF file.

---

#### GET `/attendance/students/{student_id}/report/excel`
Download Excel attendance report.

---

### Face Recognition

#### POST `/attendance/face/enroll/{student_id}`
Enroll student faces. Upload minimum 5 images.

**Content-Type:** `multipart/form-data`  
**Field:** `images[]` (multiple files)

**Response:**
```json
{
  "student_id": "uuid",
  "enrolled": true,
  "images_used": 5,
  "message": "Face enrolled successfully."
}
```

---

#### POST `/attendance/face/recognize/frame`
Single-frame face recognition.

**Content-Type:** `multipart/form-data`  
**Fields:** `session_id` (UUID), `frame` (image file)

**Response:**
```json
{
  "recognized": [{"student_id": "uuid", "confidence": 0.93, "bbox": [100,100,200,200]}],
  "newly_marked": [{"student_id": "uuid", "confidence": 0.93}],
  "unknown": 1,
  "total_faces": 3,
  "processing_ms": 145
}
```

---

#### WebSocket `/attendance/face/live/{session_id}`
Live face recognition stream.

**Send:**
```json
{ "frame": "<base64_encoded_jpeg>" }
```

**Receive:**
```json
{
  "recognized": [{"student_id": "uuid", "confidence": 0.91, "bbox": [...]}],
  "newly_marked": [...],
  "unknown": 0,
  "total_faces": 2,
  "processing_ms": 120
}
```

---

## AI Performance Prediction

#### POST `/predictions/predict`
Run AI prediction for a single student.

**Request Body:**
```json
{
  "student_id": "uuid",
  "semester": 4,
  "attendance_pct": 82.5,
  "internal_avg": 67.0,
  "assignment_avg": 72.0,
  "quiz_avg": 68.0,
  "prev_gpa": 7.8,
  "participation": 6.5
}
```

**Response `200`:**
```json
{
  "student_id": "uuid",
  "semester": 4,
  "predicted_grade": "B",
  "failure_probability": 0.12,
  "risk_level": "low",
  "predicted_sgpa": 8.0,
  "confidence_score": 0.87,
  "model_used": "random_forest",
  "model_accuracy": 89.3,
  "suggestions": [
    "📅 Maintain attendance above 85% for better performance.",
    "📚 Review quiz topics — scores can be improved."
  ],
  "model_comparison": {
    "random_forest": {"accuracy": 89.3, "f1_score": 88.1, "cv_mean": 87.5},
    "xgboost": {"accuracy": 91.2, "f1_score": 90.8, "cv_mean": 90.1},
    "decision_tree": {"accuracy": 83.4, "f1_score": 82.9, "cv_mean": 81.3},
    "gradient_boosting": {"accuracy": 90.1, "f1_score": 89.7, "cv_mean": 89.2},
    "logistic_regression": {"accuracy": 78.5, "f1_score": 77.9, "cv_mean": 77.1}
  }
}
```

---

#### POST `/predictions/batch-predict`
Run predictions for all students in a batch.

**Request Body:**
```json
{ "batch_id": "uuid", "semester": 4 }
```

---

#### GET `/predictions/students/{student_id}`
Get all historical predictions for a student.

---

#### GET `/predictions/models/compare`
Compare accuracy metrics of all 5 ML models.

---

#### POST `/predictions/models/retrain`
Retrain models on latest data from DB.

**Required Role:** `teacher`, `admin`

---

#### GET `/predictions/batch/{batch_id}/risk-report`
Risk distribution and high-risk student list for a batch.

**Response:**
```json
{
  "batch_id": "uuid",
  "total_predictions": 60,
  "risk_distribution": {"low": 38, "medium": 15, "high": 7},
  "high_risk_students": [
    {"student_id": "uuid", "failure_probability": 0.72, "predicted_grade": "F"}
  ]
}
```

---

## AI Chatbot

#### POST `/chatbot/chat`
Send a message to the AI chatbot.

**Request Body:**
```json
{
  "message": "What is the admission process?",
  "session_id": "optional-session-id",
  "language": "en",
  "voice_response": false
}
```

**Response `200`:**
```json
{
  "response": "Admissions open every June-July...",
  "session_id": "uuid",
  "intent": "admissions",
  "confidence": 0.92,
  "sources": ["admissions"],
  "suggestions": ["What documents are needed?", "Is there an entrance exam?"],
  "voice_b64": null
}
```

---

#### POST `/chatbot/voice-input`
Upload voice audio for transcription and response.

**Content-Type:** `multipart/form-data`  
**Field:** `audio` (WAV/MP3 file)

**Response:**
```json
{
  "transcript": "What is the fee structure?",
  "response": "B.Tech tuition fee is approximately ₹85,000/year...",
  "intent": "fees",
  "suggestions": [...],
  "voice_b64": "<base64_mp3>"
}
```

---

#### GET `/chatbot/sessions/{session_id}/history`
Get conversation history for a session.

---

#### DELETE `/chatbot/sessions/{session_id}`
Clear conversation history.

---

#### POST `/chatbot/knowledge`
Add Q&A to knowledge base. **Required Role:** `admin`

```json
{
  "question": "What is the canteen timing?",
  "answer": "Canteen is open 8 AM to 8 PM Monday-Saturday.",
  "category": "general"
}
```

---

## Dashboards

#### GET `/dashboard/admin`
Admin dashboard stats (total students, attendance %, fee collection, risk distribution).

**Required Role:** `admin`

---

#### GET `/dashboard/teacher`
Teacher dashboard (today's classes, batch attendance, at-risk students).

**Required Role:** `teacher`, `admin`

---

#### GET `/dashboard/student`
Student dashboard (attendance, results, AI prediction, timetable, fee).

**Required Role:** `student`

---

#### GET `/dashboard/parent`
Parent dashboard (child's attendance, results, fee, AI summary).

**Required Role:** `parent`

---

#### GET `/dashboard/analytics/attendance`
Attendance analytics data for charts.

**Query Params:** `department_id`

---

#### GET `/dashboard/analytics/performance`
Performance analytics (grade distribution, trends).

**Query Params:** `batch_id`

---

#### GET `/dashboard/analytics/fees`
Fee collection analytics.

**Required Role:** `admin`

---

## Fee Management

#### POST `/fees/structures`
Create a fee structure. **Required Role:** `admin`

---

#### GET `/fees/structures`
List fee structures.

**Query Params:** `course_id`

---

#### POST `/fees/invoices/generate`
Bulk generate invoices for all students in a course.

**Query Params:** `course_id`, `academic_year_id`

---

#### GET `/fees/invoices/student/{student_id}`
Get all fee invoices for a student.

---

#### POST `/fees/pay/initiate`
Initiate Razorpay payment order.

```json
{ "invoice_id": "uuid", "amount": 85000, "payment_method": "online" }
```

**Response:**
```json
{
  "order_id": "order_xxx",
  "amount": 85000,
  "currency": "INR",
  "key": "rzp_test_xxx"
}
```

---

#### POST `/fees/pay/verify`
Verify Razorpay payment and record transaction.

**Query Params:** `razorpay_order_id`, `razorpay_payment_id`, `razorpay_signature`

---

#### GET `/fees/invoices/{invoice_id}/receipt/pdf`
Download fee receipt PDF.

---

## Examination

#### POST `/examinations`
Create an examination.

```json
{
  "name": "Data Structures Internal-1",
  "exam_type": "internal",
  "subject_id": "uuid",
  "batch_id": "uuid",
  "exam_date": "2024-09-15",
  "total_marks": 30,
  "passing_marks": 12
}
```

---

#### GET `/examinations`
List examinations.

**Query Params:** `batch_id`, `subject_id`, `exam_type`

---

#### POST `/examinations/marks`
Enter marks for multiple students.

```json
{
  "exam_id": "uuid",
  "entries": [
    { "exam_id": "uuid", "student_id": "uuid", "marks_obtained": 24.5, "is_absent": false },
    { "exam_id": "uuid", "student_id": "uuid", "marks_obtained": null, "is_absent": true }
  ]
}
```

---

#### GET `/examinations/results/student/{student_id}`
Get student's exam results.

**Query Params:** `semester`

---

#### POST `/examinations/results/publish/{exam_id}`
Publish results for an exam.

---

## Library

#### POST `/library/books`
Add a book. **Required Role:** `admin`

---

#### GET `/library/books`
Search books.

**Query Params:** `query`, `category`, `page`, `limit`

---

#### POST `/library/issue`
Issue a book to a student. **Required Role:** `admin`

```json
{ "book_id": "uuid", "student_id": "uuid" }
```

---

#### POST `/library/return/{issue_id}`
Return a book. Calculates late fees.

---

#### GET `/library/student/{student_id}/history`
Get student's book issue/return history.

---

## Error Responses

All errors follow this format:

```json
{ "detail": "Human-readable error message." }
```

| Status | Meaning |
|--------|---------|
| `400` | Bad Request — invalid input |
| `401` | Unauthorized — missing/invalid token |
| `403` | Forbidden — insufficient role |
| `404` | Not Found |
| `422` | Validation Error — Pydantic schema mismatch |
| `429` | Too Many Requests — rate limited |
| `500` | Internal Server Error |

---

## Rate Limiting

- General API: **100 requests/minute** per user
- Auth endpoints: **10 requests/minute** per IP
- Headers returned: `X-RateLimit-Limit`, `X-RateLimit-Remaining`

---

## Interactive API Docs

- Swagger UI: `http://localhost:8000/api/docs`
- ReDoc: `http://localhost:8000/api/redoc`
- OpenAPI JSON: `http://localhost:8000/api/openapi.json`
