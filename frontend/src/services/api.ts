/**
 * Axios API client with JWT interceptors, auto-refresh, and error handling.
 */
import axios, { type AxiosInstance, type AxiosRequestConfig } from 'axios';

const BASE_URL = import.meta.env.VITE_API_URL || '/api/v1';

// Create the main axios instance
const api: AxiosInstance = axios.create({
  baseURL: BASE_URL,
  headers: { 'Content-Type': 'application/json' },
  timeout: 30000,
});

// ─── Request Interceptor ─────────────────────────────────────────────────────

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// ─── Response Interceptor (Auto-Refresh) ─────────────────────────────────────

let isRefreshing = false;
let failedQueue: Array<{ resolve: (v: string) => void; reject: (e: unknown) => void }> = [];

const processQueue = (error: unknown, token: string | null = null) => {
  failedQueue.forEach((p) => (error ? p.reject(error) : p.resolve(token!)));
  failedQueue = [];
};

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config as AxiosRequestConfig & { _retry?: boolean };

    if (error.response?.status === 401 && !originalRequest._retry) {
      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          failedQueue.push({ resolve, reject });
        }).then((token) => {
          if (originalRequest.headers) {
            originalRequest.headers['Authorization'] = `Bearer ${token}`;
          }
          return api(originalRequest);
        });
      }

      originalRequest._retry = true;
      isRefreshing = true;

      const refreshToken = localStorage.getItem('refresh_token');
      if (!refreshToken) {
        isRefreshing = false;
        window.location.href = '/login';
        return Promise.reject(error);
      }

      try {
        const response = await axios.post(`${BASE_URL}/auth/refresh`, {
          refresh_token: refreshToken,
        });
        const { access_token, refresh_token: newRefresh } = response.data;
        localStorage.setItem('access_token', access_token);
        localStorage.setItem('refresh_token', newRefresh);
        processQueue(null, access_token);
        if (originalRequest.headers) {
          originalRequest.headers['Authorization'] = `Bearer ${access_token}`;
        }
        return api(originalRequest);
      } catch (refreshError) {
        processQueue(refreshError);
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        window.location.href = '/login';
        return Promise.reject(refreshError);
      } finally {
        isRefreshing = false;
      }
    }

    return Promise.reject(error);
  }
);

export default api;

// ─── Typed Service Helpers ────────────────────────────────────────────────────

export const authService = {
  login: (email: string, password: string) =>
    api.post('/auth/login', new URLSearchParams({ username: email, password }), {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    }),
  register: (data: { email: string; password: string; role: string; full_name: string }) =>
    api.post('/auth/register', data),
  logout: () => api.post('/auth/logout'),
  getMe: () => api.get('/auth/me'),
  forgotPassword: (email: string) => api.post('/auth/forgot-password', { email }),
};

export const studentService = {
  list: (params?: Record<string, unknown>) => api.get('/students', { params }),
  getById: (id: string) => api.get(`/students/${id}`),
  create: (data: unknown) => api.post('/students', data),
  update: (id: string, data: unknown) => api.patch(`/students/${id}`, data),
  delete: (id: string) => api.delete(`/students/${id}`),
  uploadAvatar: (id: string, file: File) => {
    const form = new FormData();
    form.append('file', file);
    return api.post(`/students/${id}/avatar`, form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  scanDocument: (file: File) => {
    const form = new FormData();
    form.append('file', file);
    return api.post('/students/scan-document', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
};

export const teacherService = {
  list: (params?: Record<string, unknown>) => api.get('/teachers', { params }),
  getById: (id: string) => api.get(`/teachers/${id}`),
  create: (data: unknown) => api.post('/teachers', data),
};

export const attendanceService = {
  createSession: (data: unknown) => api.post('/attendance/sessions', data),
  markAttendance: (data: unknown) => api.post('/attendance/mark', data),
  getSessionRecords: (sessionId: string) => api.get(`/attendance/sessions/${sessionId}/records`),
  getStudentSummary: (studentId: string, subjectId?: string) =>
    api.get(`/attendance/students/${studentId}/summary`, { params: { subject_id: subjectId } }),
  getBatchReport: (batchId: string, params?: Record<string, unknown>) =>
    api.get(`/attendance/batch/${batchId}/report`, { params }),
  enrollFace: (studentId: string, images: File[]) => {
    const form = new FormData();
    images.forEach((img) => form.append('images', img));
    return api.post(`/attendance/face/enroll/${studentId}`, form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  downloadPDF: (studentId: string) =>
    api.get(`/attendance/students/${studentId}/report/pdf`, { responseType: 'blob' }),
  downloadExcel: (studentId: string) =>
    api.get(`/attendance/students/${studentId}/report/excel`, { responseType: 'blob' }),
};

export const predictionService = {
  predict: (data: unknown) => api.post('/predictions/predict', data),
  batchPredict: (data: unknown) => api.post('/predictions/batch-predict', data),
  getStudentPredictions: (studentId: string) => api.get(`/predictions/students/${studentId}`),
  compareModels: () => api.get('/predictions/models/compare'),
  retrainModels: () => api.post('/predictions/models/retrain'),
  getBatchRiskReport: (batchId: string) => api.get(`/predictions/batch/${batchId}/risk-report`),
};

export const chatbotService = {
  chat: (data: { message: string; session_id?: string; language?: string; voice_response?: boolean }) =>
    api.post('/chatbot/chat', data),
  voiceInput: (audio: Blob) => {
    const form = new FormData();
    form.append('audio', audio, 'voice.wav');
    return api.post('/chatbot/voice-input', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  getHistory: (sessionId: string) => api.get(`/chatbot/sessions/${sessionId}/history`),
  clearSession: (sessionId: string) => api.delete(`/chatbot/sessions/${sessionId}`),
};

export const dashboardService = {
  admin: () => api.get('/dashboard/admin'),
  teacher: () => api.get('/dashboard/teacher'),
  student: () => api.get('/dashboard/student'),
  parent: () => api.get('/dashboard/parent'),
  attendanceAnalytics: (params?: Record<string, unknown>) =>
    api.get('/dashboard/analytics/attendance', { params }),
  performanceAnalytics: (params?: Record<string, unknown>) =>
    api.get('/dashboard/analytics/performance', { params }),
  feeAnalytics: () => api.get('/dashboard/analytics/fees'),
};

export const feeService = {
  getStudentInvoices: (studentId: string) => api.get(`/fees/invoices/student/${studentId}`),
  initiatePayment: (data: unknown) => api.post('/fees/pay/initiate', data),
  downloadReceipt: (invoiceId: string) =>
    api.get(`/fees/invoices/${invoiceId}/receipt/pdf`, { responseType: 'blob' }),
};

export const academicService = {
  getDepartments: () => api.get('/academic/departments'),
  getCourses: (departmentId?: string) =>
    api.get('/academic/courses', { params: { department_id: departmentId } }),
  getSubjects: (courseId?: string, semester?: number) =>
    api.get('/academic/subjects', { params: { course_id: courseId, semester } }),
  getBatches: (courseId?: string) =>
    api.get('/academic/batches', { params: { course_id: courseId } }),
  getTimetable: (batchId: string) => api.get(`/academic/timetable/batch/${batchId}`),
};

export const noticeService = {
  list: (params?: Record<string, unknown>) => api.get('/notices', { params }),
  listEvents: () => api.get('/notices/events'),
};

export const examService = {
  list: (params?: Record<string, unknown>) => api.get('/examinations', { params }),
  getStudentResults: (studentId: string, semester?: number) =>
    api.get(`/examinations/results/student/${studentId}`, { params: { semester } }),
};

export const placementService = {
  listDrives: (status?: string) => api.get('/placements/drives', { params: { status } }),
  applyForDrive: (driveId: string) => api.post(`/placements/drives/${driveId}/apply`),
  getAnalytics: () => api.get('/placements/analytics'),
};

export const libraryService = {
  searchBooks: (query?: string, category?: string, page = 1, limit = 20) =>
    api.get('/library/books', { params: { query, category, page, limit } }),
  getHistory: (studentId: string) =>
    api.get(`/library/student/${studentId}/history`),
};

export const complaintService = {
  submit: (data: { category: string; subject: string; description: string; priority?: string }) =>
    api.post('/complaints', data),
  list: (params?: Record<string, unknown>) => api.get('/complaints', { params }),
  getMyComplaints: () => api.get('/complaints/my'),
  resolve: (id: string, data: { resolution: string; status?: string }) =>
    api.patch(`/complaints/${id}/resolve`, data),
  submitFeedback: (data: { target_type: string; target_id?: string; rating: number; comment?: string; is_anonymous?: boolean }) =>
    api.post('/complaints/feedback', data),
};
