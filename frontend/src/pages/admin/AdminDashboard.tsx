/**
 * Admin Dashboard — stats cards, charts, AI insights, recent activity.
 */
import { useQuery } from '@tanstack/react-query';
import {
  Chart as ChartJS, CategoryScale, LinearScale, BarElement,
  LineElement, PointElement, ArcElement, Title, Tooltip, Legend, Filler,
} from 'chart.js';
import { Bar, Line, Doughnut } from 'react-chartjs-2';
import {
  Users, GraduationCap, TrendingUp, DollarSign,
  AlertTriangle, Calendar, Activity, Brain,
} from 'lucide-react';
import DashboardLayout from '@/components/layout/DashboardLayout';
import { dashboardService } from '@/services/api';
import LoadingSpinner from '@/components/ui/LoadingSpinner';

ChartJS.register(
  CategoryScale, LinearScale, BarElement, LineElement, PointElement,
  ArcElement, Title, Tooltip, Legend, Filler
);

interface StatCardProps {
  title: string;
  value: string | number;
  icon: React.ReactNode;
  change?: string;
  changeType?: 'positive' | 'negative' | 'neutral';
  color: string;
}

function StatCard({ title, value, icon, change, changeType, color }: StatCardProps) {
  return (
    <div className="rounded-xl bg-white p-6 shadow-card">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm font-medium text-gray-500">{title}</p>
          <p className="mt-1 text-3xl font-bold text-gray-800">{value}</p>
          {change && (
            <p className={`mt-1 text-xs font-medium ${
              changeType === 'positive' ? 'text-green-600' :
              changeType === 'negative' ? 'text-red-500' : 'text-gray-500'
            }`}>
              {change}
            </p>
          )}
        </div>
        <div className={`flex h-12 w-12 items-center justify-center rounded-xl ${color}`}>
          {icon}
        </div>
      </div>
    </div>
  );
}

export default function AdminDashboard() {
  const { data, isLoading } = useQuery({
    queryKey: ['admin-dashboard'],
    queryFn: () => dashboardService.admin().then((r) => r.data),
  });

  // Mock data for display when API is loading or unavailable
  const stats = data ?? {
    total_students: 1247,
    total_teachers: 86,
    total_departments: 8,
    total_courses: 12,
    today_attendance_pct: 83.4,
    monthly_fee_collection: 1875000,
    pending_complaints: 14,
    upcoming_exams: 6,
    risk_distribution: { low: 820, medium: 310, high: 117 },
    department_stats: [
      { name: 'CSE', students: 380 },
      { name: 'ECE', students: 290 },
      { name: 'ME', students: 210 },
      { name: 'CE', students: 180 },
      { name: 'EEE', students: 120 },
      { name: 'MBA', students: 67 },
    ],
    attendance_trend: [
      { date: 'Mon', percentage: 86 },
      { date: 'Tue', percentage: 82 },
      { date: 'Wed', percentage: 88 },
      { date: 'Thu', percentage: 79 },
      { date: 'Fri', percentage: 83 },
    ],
  };

  const attendanceTrendData = {
    labels: stats.attendance_trend?.map((d: any) => d.date) ?? [],
    datasets: [{
      label: 'Attendance %',
      data: stats.attendance_trend?.map((d: any) => d.percentage) ?? [],
      borderColor: '#3b82f6',
      backgroundColor: 'rgba(59,130,246,0.1)',
      fill: true,
      tension: 0.4,
    }],
  };

  const deptData = {
    labels: stats.department_stats?.map((d: any) => d.name) ?? [],
    datasets: [{
      data: stats.department_stats?.map((d: any) => d.students) ?? [],
      backgroundColor: ['#3b82f6','#8b5cf6','#10b981','#f59e0b','#ef4444','#06b6d4'],
      borderWidth: 0,
    }],
  };

  const riskData = {
    labels: ['Low Risk', 'Medium Risk', 'High Risk'],
    datasets: [{
      data: [
        stats.risk_distribution?.low ?? 0,
        stats.risk_distribution?.medium ?? 0,
        stats.risk_distribution?.high ?? 0,
      ],
      backgroundColor: ['#10b981', '#f59e0b', '#ef4444'],
      borderWidth: 0,
    }],
  };

  return (
    <DashboardLayout title="Admin Dashboard">
      {isLoading && <LoadingSpinner text="Loading dashboard..." />}

      {/* Stat Cards */}
      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard
          title="Total Students"
          value={stats.total_students.toLocaleString()}
          icon={<GraduationCap size={22} className="text-white" />}
          color="bg-primary-500"
          change="+23 this semester"
          changeType="positive"
        />
        <StatCard
          title="Total Teachers"
          value={stats.total_teachers}
          icon={<Users size={22} className="text-white" />}
          color="bg-purple-500"
          change="Across 8 departments"
          changeType="neutral"
        />
        <StatCard
          title="Today's Attendance"
          value={`${stats.today_attendance_pct}%`}
          icon={<Activity size={22} className="text-white" />}
          color="bg-green-500"
          change={stats.today_attendance_pct >= 80 ? 'Good standing' : 'Below target'}
          changeType={stats.today_attendance_pct >= 80 ? 'positive' : 'negative'}
        />
        <StatCard
          title="Fee Collection"
          value={`₹${(stats.monthly_fee_collection / 100000).toFixed(1)}L`}
          icon={<DollarSign size={22} className="text-white" />}
          color="bg-amber-500"
          change="This month"
          changeType="neutral"
        />
      </div>

      {/* Secondary Stats */}
      <div className="mt-5 grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard
          title="Departments"
          value={stats.total_departments}
          icon={<BookOpen size={22} className="text-white" />}
          color="bg-cyan-500"
        />
        <StatCard
          title="Courses"
          value={stats.total_courses}
          icon={<TrendingUp size={22} className="text-white" />}
          color="bg-indigo-500"
        />
        <StatCard
          title="Pending Complaints"
          value={stats.pending_complaints}
          icon={<AlertTriangle size={22} className="text-white" />}
          color="bg-red-500"
          change="Needs attention"
          changeType={stats.pending_complaints > 10 ? 'negative' : 'positive'}
        />
        <StatCard
          title="Upcoming Exams"
          value={stats.upcoming_exams}
          icon={<Calendar size={22} className="text-white" />}
          color="bg-pink-500"
          change="In next 7 days"
          changeType="neutral"
        />
      </div>

      {/* Charts Row */}
      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Attendance Trend */}
        <div className="lg:col-span-2 rounded-xl bg-white p-6 shadow-card">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-base font-semibold text-gray-800">Weekly Attendance Trend</h2>
            <span className="rounded-full bg-blue-50 px-3 py-1 text-xs font-medium text-blue-700">
              This Week
            </span>
          </div>
          <Line
            data={attendanceTrendData}
            options={{
              responsive: true,
              plugins: { legend: { display: false } },
              scales: {
                y: { min: 60, max: 100, grid: { color: '#f3f4f6' } },
                x: { grid: { display: false } },
              },
            }}
          />
        </div>

        {/* Dept Distribution */}
        <div className="rounded-xl bg-white p-6 shadow-card">
          <h2 className="mb-4 text-base font-semibold text-gray-800">Students by Department</h2>
          <Doughnut
            data={deptData}
            options={{
              responsive: true,
              plugins: {
                legend: { position: 'bottom', labels: { font: { size: 11 } } },
              },
              cutout: '65%',
            }}
          />
        </div>
      </div>

      {/* AI Risk Distribution */}
      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div className="rounded-xl bg-white p-6 shadow-card">
          <div className="mb-4 flex items-center gap-2">
            <Brain size={20} className="text-purple-600" />
            <h2 className="text-base font-semibold text-gray-800">AI Risk Distribution</h2>
          </div>
          <Doughnut
            data={riskData}
            options={{
              responsive: true,
              plugins: { legend: { position: 'right' } },
              cutout: '60%',
            }}
          />
          <div className="mt-4 grid grid-cols-3 gap-3 text-center text-sm">
            <div className="rounded-lg bg-green-50 p-2">
              <p className="font-bold text-green-700">{stats.risk_distribution?.low}</p>
              <p className="text-green-600 text-xs">Low Risk</p>
            </div>
            <div className="rounded-lg bg-amber-50 p-2">
              <p className="font-bold text-amber-700">{stats.risk_distribution?.medium}</p>
              <p className="text-amber-600 text-xs">Medium</p>
            </div>
            <div className="rounded-lg bg-red-50 p-2">
              <p className="font-bold text-red-700">{stats.risk_distribution?.high}</p>
              <p className="text-red-600 text-xs">High Risk</p>
            </div>
          </div>
        </div>

        {/* Department Bar Chart */}
        <div className="rounded-xl bg-white p-6 shadow-card">
          <h2 className="mb-4 text-base font-semibold text-gray-800">Department-wise Students</h2>
          <Bar
            data={{
              labels: stats.department_stats?.map((d: any) => d.name),
              datasets: [{
                label: 'Students',
                data: stats.department_stats?.map((d: any) => d.students),
                backgroundColor: '#3b82f6',
                borderRadius: 6,
              }],
            }}
            options={{
              responsive: true,
              plugins: { legend: { display: false } },
              scales: { y: { grid: { color: '#f3f4f6' } }, x: { grid: { display: false } } },
            }}
          />
        </div>
      </div>
    </DashboardLayout>
  );
}

// Missing import fix
function BookOpen({ size, className }: { size: number; className: string }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" className={className}
      stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/>
      <path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>
    </svg>
  );
}
