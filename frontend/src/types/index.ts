// ─── Core Types ───────────────────────────────────────────────────────────────

export type Role = 'admin' | 'teacher' | 'student' | 'parent';

export interface User {
  id: string;
  email: string;
  role: Role;
  is_verified: boolean;
  avatar_url?: string;
}

export interface AuthState {
  user: User | null;
  accessToken: string | null;
  refreshToken: string | null;
  isAuthenticated: boolean;
}

// ─── Academic Types ───────────────────────────────────────────────────────────

export interface Department {
  id: string;
  code: string;
  name: string;
  description?: string;
  is_active: boolean;
}

export interface Course {
  id: string;
  code: string;
  name: string;
  department_id: string;
  duration_years: number;
  total_semesters: number;
  degree_type?: string;
}

export interface Subject {
  id: string;
  code: string;
  name: string;
  course_id: string;
  semester: number;
  credits: number;
  subject_type: 'theory' | 'lab' | 'project';
}

export interface Batch {
  id: string;
  name: string;
  course_id: string;
  section?: string;
  current_semester: number;
  max_strength: number;
}

// ─── Student Types ────────────────────────────────────────────────────────────

export interface Student {
  id: string;
  user_id: string;
  roll_number: string;
  full_name: string;
  email: string;
  department_id: string;
  course_id: string;
  batch_id?: string;
  current_semester: number;
  admission_date: string;
  dob?: string;
  gender?: string;
  phone?: string;
  guardian_name?: string;
  guardian_phone?: string;
  face_registered: boolean;
  avatar_url?: string;
}

export interface Teacher {
  id: string;
  user_id: string;
  employee_id: string;
  full_name: string;
  email: string;
  department_id: string;
  designation?: string;
  qualification?: string;
  experience_years: number;
  phone?: string;
}

// ─── Attendance Types ─────────────────────────────────────────────────────────

export interface AttendanceSession {
  id: string;
  subject_id: string;
  teacher_id: string;
  batch_id: string;
  session_date: string;
  session_type: 'manual' | 'face_recognition';
  total_present: number;
  total_absent: number;
  is_finalized: boolean;
}

export interface AttendanceRecord {
  id: string;
  session_id: string;
  student_id: string;
  status: 'present' | 'absent' | 'late' | 'excused';
  marked_by: 'manual' | 'face_ai';
  confidence?: number;
}

export interface AttendanceSummary {
  student_id: string;
  subject_id?: string;
  total_classes: number;
  total_present: number;
  total_absent: number;
  percentage: number;
}

// ─── Examination Types ────────────────────────────────────────────────────────

export interface Examination {
  id: string;
  name: string;
  exam_type: 'internal' | 'midterm' | 'final' | 'quiz';
  subject_id: string;
  batch_id: string;
  exam_date: string;
  total_marks: number;
  passing_marks: number;
  venue?: string;
}

export interface ExamResult {
  id: string;
  exam_id: string;
  student_id: string;
  marks_obtained?: number;
  grade?: string;
  is_absent: boolean;
  is_published: boolean;
}

// ─── AI Types ─────────────────────────────────────────────────────────────────

export type RiskLevel = 'low' | 'medium' | 'high';

export interface AIPrediction {
  student_id: string;
  semester: number;
  predicted_grade: string;
  failure_probability: number;
  risk_level: RiskLevel;
  predicted_sgpa: number;
  confidence_score: number;
  model_used: string;
  model_accuracy: number;
  suggestions: string[];
  model_comparison: Record<string, {
    accuracy: number;
    f1_score: number;
    cv_mean: number;
  }>;
  // Input echo fields returned alongside prediction result
  attendance_pct?: number;
  internal_avg?: number;
  assignment_avg?: number;
  quiz_avg?: number;
  prev_gpa?: number;
  participation?: number;
}

export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
}

export interface ChatResponse {
  response: string;
  session_id: string;
  intent: string;
  confidence: number;
  sources: string[];
  suggestions: string[];
  voice_b64?: string;
}

// ─── Fee Types ────────────────────────────────────────────────────────────────

export interface FeeInvoice {
  id: string;
  invoice_number: string;
  student_id: string;
  amount_due: number;
  amount_paid: number;
  due_date: string;
  status: 'pending' | 'partial' | 'paid' | 'overdue';
}

// ─── Pagination ───────────────────────────────────────────────────────────────

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  limit: number;
  total_pages: number;
}

// ─── Dashboard Types ──────────────────────────────────────────────────────────

export interface AdminDashboard {
  total_students: number;
  total_teachers: number;
  total_departments: number;
  total_courses: number;
  today_attendance_pct: number;
  monthly_fee_collection: number;
  pending_complaints: number;
  upcoming_exams: number;
  risk_distribution: { low: number; medium: number; high: number };
  department_stats: Array<{ name: string; students: number }>;
  attendance_trend: Array<{ date: string; percentage: number }>;
}

export interface StudentDashboard {
  attendance_summary: AttendanceSummary[];
  overall_attendance_pct: number;
  latest_results: ExamResult[];
  ai_prediction?: AIPrediction;
  fee_status: FeeInvoice | null;
  today_timetable: Array<{ time: string; subject: string; room: string }>;
  notifications: Array<{ title: string; body: string; created_at: string }>;
}
