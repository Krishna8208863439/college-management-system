# User Manual
## AI Smart College Management Ecosystem

---

## Getting Started

### Accessing the System

Open your browser and navigate to: `http://localhost:3000`

The system supports Chrome 90+, Firefox 88+, Edge 90+, and Safari 14+.

### Login

1. Enter your registered email address and password
2. Click **Sign In**
3. You will be automatically redirected to your role-specific dashboard

**Demo accounts for testing:**
- Admin: `admin@college.edu` / `Admin@123`
- Teacher: `teacher01@college.edu` / `Teacher@123`  
- Student: `student01@college.edu` / `Student@123`

---

## Admin Guide

### Dashboard
The Admin Dashboard provides an at-a-glance overview:
- **Total Students / Teachers** — current enrollment figures
- **Today's Attendance %** — real-time class attendance
- **Monthly Fee Collection** — revenue summary
- **AI Risk Distribution** — students by risk level (Low / Medium / High)
- **Department-wise Charts** — student distribution across departments
- **Weekly Attendance Trend** — 7-day attendance line chart

### Managing Students
1. Navigate to **Students** in the sidebar
2. Click **Add Student** to register a new student
3. Fill in all required fields: Email, Roll Number, Department, Course, Batch
4. Click **Save** — the student receives login credentials via email
5. Use the **Search** bar to find students by name or roll number
6. Click the **Eye icon** to view full profile, **Pencil** to edit, **Trash** to delete

### Managing Teachers
1. Navigate to **Teachers** → **Add Teacher**
2. Enter employee details: Employee ID, Department, Designation
3. Assign subjects via the **Subjects** tab on teacher profile
4. Teacher receives login credentials automatically

### Fee Management
1. Go to **Fee Management** → **Fee Structures**
2. Create fee structure per course (tuition, exam, hostel, transport fees)
3. Click **Generate Invoices** to bulk-create invoices for all students
4. Monitor payment status: **Paid / Pending / Overdue**
5. Download collection report via **Export**

### Placement Drives
1. Navigate to **Placements** → **Add Drive**
2. Enter company details, package, minimum CGPA requirement
3. Set application deadline and drive date
4. View applicants after students register
5. Update status: Applied → Shortlisted → Selected/Rejected

### Notice Board
1. Go to **Notices** → **Create Notice**
2. Set title, content, category (academic/exam/urgent/general)
3. Choose target audience: All / Students / Teachers / Admin
4. Pin important notices for prominent display
5. Set expiry date for time-sensitive announcements

---

## Teacher Guide

### Dashboard
Teacher Dashboard shows:
- **Today's Classes** — scheduled sessions for the day
- **Batch Attendance Overview** — average attendance per batch
- **Students at Risk** — AI-identified high-risk students needing attention
- **Upcoming Exams** — scheduled examinations

### Marking Attendance (Manual)
1. Navigate to **Attendance** → **Mark Attendance**
2. Select **Batch** and **Subject** from dropdowns
3. Choose **Date** (defaults to today)
4. For each student, click **Present** ✅, **Absent** ✗, or **Late** L
5. Use **Mark All Present** for quick bulk marking
6. Click **Save** to finalize

### Face Recognition Attendance
1. Navigate to **Face Recognition** in the sidebar
2. Enter the **Session ID** (created from the attendance module)
3. Ensure classroom is adequately lit
4. Click **Start Recognition**
5. Students' faces are automatically detected and marked present
6. Unknown faces are highlighted with amber color
7. **Marked Present** list updates in real-time on the right panel
8. Click **Stop** when session is complete

**Tips for best accuracy:**
- Ensure room lighting is adequate (avoid strong backlighting)
- Students should face the camera directly
- Optimal distance: 1–3 meters from camera
- Recommend 720p or higher resolution webcam

### Enrolling Student Faces
1. Go to **Face Recognition** → **Enroll Student**
2. Select the student from the dropdown
3. Click **Capture Face** — the webcam activates
4. Capture at least **5 images** from slightly different angles
5. Click **Enroll** — the AI trains on the captured images
6. Student is now recognized in future sessions

### Entering Marks
1. Navigate to **Marks Entry**
2. Select examination from the dropdown
3. Enter marks for each student in the table
4. Use Tab key to move between cells quickly
5. Enter `0` for absent students or check **Absent** checkbox
6. Click **Save All Marks**
7. Click **Publish Results** when ready to make results visible to students

### AI Performance Prediction
1. Go to **AI Predictions**
2. Enter student data using the sliders:
   - Attendance %, Internal marks, Assignment & Quiz scores
   - Previous GPA, Participation score
3. Click **Run AI Prediction**
4. View: Predicted Grade, Risk Level, Failure Probability
5. Scroll to see **Improvement Suggestions** to share with the student
6. Use **Batch Predict** to run predictions for all students simultaneously
7. View **Model Comparison** chart to understand which ML model is most accurate

---

## Student Guide

### Dashboard
Your personal dashboard shows:
- **Attendance Summary** — overall % and per-subject breakdown
- **Predicted Grade** — AI-predicted performance for current semester
- **Fee Status** — pending amount and due date
- **Today's Timetable** — today's class schedule
- **AI Suggestions** — personalized improvement tips

### Checking Attendance
1. Navigate to **Attendance** in the sidebar
2. View attendance percentage per subject
3. Subjects below 75% are highlighted in **red** (short attendance)
4. Click **Download PDF** to save official attendance report

### Viewing Results
1. Go to **Results** in the sidebar
2. View marks and grades for each subject
3. Click **Download Marksheet** for official PDF
4. SGPA and CGPA are displayed at the top

### Using the AI Chatbot
1. Click **AI Chatbot** in the sidebar
2. Type your question in the message box and press Enter
3. Use **suggested questions** (shown below the chat) for quick queries
4. Click the **Microphone** icon to use voice input
5. Enable **Voice Response** toggle to hear answers spoken aloud
6. The chatbot can answer questions about admissions, fees, courses, timetable, placement, library, and hostel

**Common questions to ask:**
- "What is the fee structure for B.Tech CSE?"
- "How can I apply for a scholarship?"
- "When are the semester exams?"
- "What are the library timings?"
- "Who are the top placement companies?"

### Fee Payment
1. Navigate to **Fee Status** in the dashboard or sidebar
2. View pending invoices with amounts and due dates
3. Click **Pay Now** to initiate online payment
4. You will be redirected to the secure Razorpay payment gateway
5. After successful payment, download the **Fee Receipt** as PDF

---

## Parent Guide

### Dashboard
Parents can monitor their child's:
- **Attendance %** per subject with color indicators
- **Current CGPA** and last semester SGPA
- **Fee Payment Status** — amount due and due date
- **AI Risk Level** — overall academic risk assessment
- **Subject-wise Attendance Bar Chart**

### Receiving Notifications
Parents receive automatic email notifications when:
- Student attendance drops below 75% in any subject
- Examination results are published
- Fee payment deadline is approaching
- Important notices from the college

---

## System Requirements

| Requirement | Specification |
|------------|---------------|
| Browser | Chrome 90+, Firefox 88+, Edge 90+ |
| Internet | Minimum 2 Mbps for face recognition streaming |
| Webcam | 720p minimum for face recognition |
| Microphone | Required for voice chatbot feature |
| Screen | Minimum 1024×768 resolution |

---

## Frequently Asked Questions

**Q: I forgot my password. How do I reset it?**  
A: Click "Forgot password?" on the login page. Enter your registered email and follow the reset link sent to your inbox.

**Q: The face recognition is not detecting my face. What should I do?**  
A: Ensure good lighting, face the camera directly, and check that you are enrolled (face registration must be done by admin/teacher first). Remove glasses or mask if possible during recognition.

**Q: How accurate is the AI performance prediction?**  
A: The prediction engine achieves ~91% accuracy (XGBoost model) trained on historical academic data. It is a decision-support tool — final academic decisions rest with faculty.

**Q: The chatbot gave an incorrect answer. How do I report it?**  
A: Contact your admin to update the chatbot knowledge base. Admins can add/correct Q&A entries through the Admin Panel → Chatbot → Knowledge Base.

**Q: Can I download my attendance and results offline?**  
A: Yes. PDF and Excel download options are available on both the Attendance and Results pages.
