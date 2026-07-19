import { Suspense, lazy } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { Toaster } from 'react-hot-toast';
import { AuthProvider, useAuth } from '@/context/AuthContext';
import LoadingSpinner from '@/components/ui/LoadingSpinner';

// ─── Lazy-loaded pages ────────────────────────────────────────────────────────
const LoginPage = lazy(() => import('@/pages/auth/LoginPage'));
const RegisterPage = lazy(() => import('@/pages/auth/RegisterPage'));

// Admin
const AdminDashboard = lazy(() => import('@/pages/admin/AdminDashboard'));
const StudentsPage = lazy(() => import('@/pages/admin/StudentsPage'));
const TeachersPage = lazy(() => import('@/pages/admin/TeachersPage'));
const DepartmentsPage = lazy(() => import('@/pages/admin/DepartmentsPage'));
const FeesPage = lazy(() => import('@/pages/admin/FeesPage'));
const PlacementsPage = lazy(() => import('@/pages/admin/PlacementsPage'));
const NoticesPage = lazy(() => import('@/pages/admin/NoticesPage'));
const AdminComplaintsPage = lazy(() => import('@/pages/admin/ComplaintsPage'));
const AnalyticsPage = lazy(() => import('@/pages/admin/AnalyticsPage'));
const SettingsPage = lazy(() => import('@/pages/admin/SettingsPage'));

// Teacher
const TeacherDashboard = lazy(() => import('@/pages/teacher/TeacherDashboard'));
const AttendancePage = lazy(() => import('@/pages/teacher/AttendancePage'));
const FaceAttendancePage = lazy(() => import('@/pages/teacher/FaceAttendancePage'));
const MarksPage = lazy(() => import('@/pages/teacher/MarksPage'));
const PredictionPage = lazy(() => import('@/pages/teacher/PredictionPage'));
const TeacherTimetablePage = lazy(() => import('@/pages/teacher/TimetablePage'));
const TeacherComplaintsPage = lazy(() => import('@/pages/teacher/ComplaintsPage'));

// Student
const StudentDashboard = lazy(() => import('@/pages/student/StudentDashboard'));
const StudentAttendancePage = lazy(() => import('@/pages/student/StudentAttendancePage'));
const StudentResultsPage = lazy(() => import('@/pages/student/StudentResultsPage'));
const StudentTimetablePage = lazy(() => import('@/pages/student/StudentTimetablePage'));
const StudentLibraryPage = lazy(() => import('@/pages/student/StudentLibraryPage'));
const StudentFeesPage = lazy(() => import('@/pages/student/StudentFeesPage'));
const StudentPlacementsPage = lazy(() => import('@/pages/student/StudentPlacementsPage'));
const StudentAREducationPage = lazy(() => import('@/pages/student/StudentAREducationPage'));
const StudentComplaintsPage = lazy(() => import('@/pages/student/StudentComplaintsPage'));

// Parent
const ParentDashboard = lazy(() => import('@/pages/parent/ParentDashboard'));
const ParentAttendancePage = lazy(() => import('@/pages/parent/ParentAttendancePage'));
const ParentPerformancePage = lazy(() => import('@/pages/parent/ParentPerformancePage'));
const ParentFeesPage = lazy(() => import('@/pages/parent/ParentFeesPage'));
const ParentNotificationsPage = lazy(() => import('@/pages/parent/ParentNotificationsPage'));

// Shared
const ChatbotPage = lazy(() => import('@/pages/shared/ChatbotPage'));
const ProfilePage = lazy(() => import('@/pages/shared/ProfilePage'));

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      staleTime: 5 * 60 * 1000, // 5 minutes
      refetchOnWindowFocus: false,
    },
  },
});

// ─── Protected Route ──────────────────────────────────────────────────────────

function ProtectedRoute({
  children,
  roles,
}: {
  children: React.ReactNode;
  roles?: string[];
}) {
  const { isAuthenticated, isLoading, role } = useAuth();

  if (isLoading) return <LoadingSpinner fullScreen />;
  if (!isAuthenticated) return <Navigate to="/login" replace />;
  if (roles && role && !roles.includes(role)) return <Navigate to="/unauthorized" replace />;

  return <>{children}</>;
}

// ─── Role-based redirect after login ─────────────────────────────────────────

function RootRedirect() {
  const { isAuthenticated, role, isLoading } = useAuth();
  if (isLoading) return <LoadingSpinner fullScreen />;
  if (!isAuthenticated) return <Navigate to="/login" replace />;
  const dashboards: Record<string, string> = {
    admin: '/admin',
    teacher: '/teacher',
    student: '/student',
    parent: '/parent',
  };
  return <Navigate to={dashboards[role ?? 'student'] ?? '/student'} replace />;
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        <BrowserRouter>
          <Toaster position="top-right" toastOptions={{ duration: 4000 }} />
          <Suspense fallback={<LoadingSpinner fullScreen />}>
            <Routes>
              {/* Public */}
              <Route path="/login" element={<LoginPage />} />
              <Route path="/register" element={<RegisterPage />} />
              <Route path="/" element={<RootRedirect />} />

              {/* ── Admin Routes ── */}
              <Route path="/admin" element={<ProtectedRoute roles={['admin']}><AdminDashboard /></ProtectedRoute>} />
              <Route path="/admin/students" element={<ProtectedRoute roles={['admin']}><StudentsPage /></ProtectedRoute>} />
              <Route path="/admin/teachers" element={<ProtectedRoute roles={['admin']}><TeachersPage /></ProtectedRoute>} />
              <Route path="/admin/departments" element={<ProtectedRoute roles={['admin']}><DepartmentsPage /></ProtectedRoute>} />
              <Route path="/admin/fees" element={<ProtectedRoute roles={['admin']}><FeesPage /></ProtectedRoute>} />
              <Route path="/admin/placements" element={<ProtectedRoute roles={['admin']}><PlacementsPage /></ProtectedRoute>} />
              <Route path="/admin/notices" element={<ProtectedRoute roles={['admin']}><NoticesPage /></ProtectedRoute>} />
              <Route path="/admin/complaints" element={<ProtectedRoute roles={['admin']}><AdminComplaintsPage /></ProtectedRoute>} />
              <Route path="/admin/analytics" element={<ProtectedRoute roles={['admin']}><AnalyticsPage /></ProtectedRoute>} />
              <Route path="/admin/settings" element={<ProtectedRoute roles={['admin']}><SettingsPage /></ProtectedRoute>} />

              {/* ── Teacher Routes ── */}
              <Route path="/teacher" element={<ProtectedRoute roles={['teacher', 'admin']}><TeacherDashboard /></ProtectedRoute>} />
              <Route path="/teacher/attendance" element={<ProtectedRoute roles={['teacher', 'admin']}><AttendancePage /></ProtectedRoute>} />
              <Route path="/teacher/face-attendance" element={<ProtectedRoute roles={['teacher', 'admin']}><FaceAttendancePage /></ProtectedRoute>} />
              <Route path="/teacher/marks" element={<ProtectedRoute roles={['teacher', 'admin']}><MarksPage /></ProtectedRoute>} />
              <Route path="/teacher/predictions" element={<ProtectedRoute roles={['teacher', 'admin']}><PredictionPage /></ProtectedRoute>} />
              <Route path="/teacher/timetable" element={<ProtectedRoute roles={['teacher', 'admin']}><TeacherTimetablePage /></ProtectedRoute>} />
              <Route path="/teacher/complaints" element={<ProtectedRoute roles={['teacher', 'admin']}><TeacherComplaintsPage /></ProtectedRoute>} />

              {/* ── Student Routes ── */}
              <Route path="/student" element={<ProtectedRoute roles={['student']}><StudentDashboard /></ProtectedRoute>} />
              <Route path="/student/attendance" element={<ProtectedRoute roles={['student']}><StudentAttendancePage /></ProtectedRoute>} />
              <Route path="/student/results" element={<ProtectedRoute roles={['student']}><StudentResultsPage /></ProtectedRoute>} />
              <Route path="/student/timetable" element={<ProtectedRoute roles={['student']}><StudentTimetablePage /></ProtectedRoute>} />
              <Route path="/student/library" element={<ProtectedRoute roles={['student']}><StudentLibraryPage /></ProtectedRoute>} />
              <Route path="/student/fees" element={<ProtectedRoute roles={['student']}><StudentFeesPage /></ProtectedRoute>} />
              <Route path="/student/placements" element={<ProtectedRoute roles={['student']}><StudentPlacementsPage /></ProtectedRoute>} />
              <Route path="/student/ar-education" element={<ProtectedRoute roles={['student']}><StudentAREducationPage /></ProtectedRoute>} />
              <Route path="/student/complaints" element={<ProtectedRoute roles={['student']}><StudentComplaintsPage /></ProtectedRoute>} />

              {/* ── Parent Routes ── */}
              <Route path="/parent" element={<ProtectedRoute roles={['parent']}><ParentDashboard /></ProtectedRoute>} />
              <Route path="/parent/attendance" element={<ProtectedRoute roles={['parent']}><ParentAttendancePage /></ProtectedRoute>} />
              <Route path="/parent/performance" element={<ProtectedRoute roles={['parent']}><ParentPerformancePage /></ProtectedRoute>} />
              <Route path="/parent/fees" element={<ProtectedRoute roles={['parent']}><ParentFeesPage /></ProtectedRoute>} />
              <Route path="/parent/notifications" element={<ProtectedRoute roles={['parent']}><ParentNotificationsPage /></ProtectedRoute>} />

              {/* ── Shared ── */}
              <Route path="/chatbot" element={<ProtectedRoute><ChatbotPage /></ProtectedRoute>} />
              <Route path="/profile" element={<ProtectedRoute><ProfilePage /></ProtectedRoute>} />

              {/* Fallback */}
              <Route path="/unauthorized" element={
                <div className="flex h-screen items-center justify-center">
                  <div className="text-center">
                    <h1 className="text-2xl font-bold text-gray-800">Access Denied</h1>
                    <p className="mt-2 text-gray-600">You don't have permission to view this page.</p>
                  </div>
                </div>
              } />
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </Suspense>
        </BrowserRouter>
      </AuthProvider>
    </QueryClientProvider>
  );
}
