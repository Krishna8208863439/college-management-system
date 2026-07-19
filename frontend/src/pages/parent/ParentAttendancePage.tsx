import { useQuery } from '@tanstack/react-query';
import { Line } from 'react-chartjs-2';
import {
  Chart as ChartJS, CategoryScale, LinearScale, PointElement,
  LineElement, Title, Tooltip, Legend, Filler
} from 'chart.js';
import { CalendarCheck, TrendingUp, TrendingDown, AlertTriangle, CheckCircle } from 'lucide-react';
import DashboardLayout from '@/components/layout/DashboardLayout';
import { attendanceService } from '@/services/api';

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend, Filler);

export default function ParentAttendancePage() {
  // Mock child student ID — in real app pulled from parent's linked student
  const childStudentId = 'STU-2024-001';

  const { data: summary } = useQuery({
    queryKey: ['parent-child-attendance', childStudentId],
    queryFn: () => attendanceService.getStudentSummary(childStudentId).then((r) => r.data),
  });

  const mockSummary = {
    student_name: 'Rahul Sharma',
    student_roll: 'CSE-2021-101',
    overall_percentage: 78.4,
    total_classes: 120,
    attended: 94,
    absent: 26,
    subject_wise: [
      { subject: 'Data Structures', percentage: 82, total: 30, attended: 25 },
      { subject: 'Operating Systems', percentage: 90, total: 30, attended: 27 },
      { subject: 'Machine Learning', percentage: 70, total: 30, attended: 21 },
      { subject: 'Database Lab', percentage: 73, total: 30, attended: 22 },
    ],
    monthly_trend: [65, 70, 78, 80, 85, 78, 74, 79, 82]
  };

  const data = summary ?? mockSummary;
  const isAtRisk = data.overall_percentage < 75;

  const chartData = {
    labels: ['Nov', 'Dec', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul'],
    datasets: [{
      label: 'Attendance %',
      data: data.monthly_trend,
      borderColor: isAtRisk ? 'rgb(239, 68, 68)' : 'rgb(99, 102, 241)',
      backgroundColor: isAtRisk ? 'rgba(239, 68, 68, 0.08)' : 'rgba(99, 102, 241, 0.08)',
      fill: true,
      tension: 0.4,
      pointRadius: 4,
      pointBackgroundColor: isAtRisk ? 'rgb(239, 68, 68)' : 'rgb(99, 102, 241)',
    }]
  };

  const chartOptions = {
    responsive: true,
    plugins: {
      legend: { display: false },
      tooltip: { callbacks: { label: (ctx: any) => `${ctx.parsed.y}%` } }
    },
    scales: {
      y: { min: 50, max: 100, ticks: { callback: (v: any) => `${v}%`, font: { size: 10 } }, grid: { color: 'rgba(0,0,0,0.03)' } },
      x: { ticks: { font: { size: 10 } }, grid: { display: false } }
    }
  };

  return (
    <DashboardLayout title="Child Attendance Monitor">
      <div className="space-y-6 max-w-4xl">

        {/* Alert Banner */}
        {isAtRisk && (
          <div className="rounded-xl border border-red-200 bg-red-50 p-4 flex items-start gap-3">
            <AlertTriangle size={20} className="text-red-500 mt-0.5 shrink-0" />
            <div>
              <p className="text-sm font-bold text-red-700">Attendance Below Threshold</p>
              <p className="text-xs text-red-500 mt-0.5">
                {data.student_name}'s attendance is {data.overall_percentage}% which is below the required 75% threshold. Risk of exam debarment.
              </p>
            </div>
          </div>
        )}

        {/* Stats Row */}
        <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
          {[
            { label: 'Overall %', value: `${data.overall_percentage}%`, icon: CalendarCheck, color: isAtRisk ? 'text-red-500' : 'text-indigo-500', bg: isAtRisk ? 'bg-red-50' : 'bg-indigo-50' },
            { label: 'Total Classes', value: data.total_classes, icon: CalendarCheck, color: 'text-blue-500', bg: 'bg-blue-50' },
            { label: 'Attended', value: data.attended, icon: CheckCircle, color: 'text-green-500', bg: 'bg-green-50' },
            { label: 'Absent Days', value: data.absent, icon: AlertTriangle, color: 'text-amber-500', bg: 'bg-amber-50' },
          ].map((stat) => (
            <div key={stat.label} className="rounded-xl bg-white p-5 shadow-card border border-gray-100 flex items-center gap-3">
              <div className={`rounded-lg p-2.5 ${stat.bg}`}>
                <stat.icon size={18} className={stat.color} />
              </div>
              <div>
                <p className="text-[10px] text-gray-400 font-bold uppercase">{stat.label}</p>
                <p className="text-xl font-black text-gray-800">{stat.value}</p>
              </div>
            </div>
          ))}
        </div>

        {/* Trend Chart */}
        <div className="rounded-xl bg-white p-6 shadow-card border border-gray-100">
          <h3 className="text-sm font-bold text-gray-800 mb-4">Monthly Attendance Trend</h3>
          <Line data={chartData} options={chartOptions} />
        </div>

        {/* Subject Breakdown */}
        <div className="rounded-xl bg-white p-6 shadow-card border border-gray-100">
          <h3 className="text-sm font-bold text-gray-800 mb-4 border-b border-gray-50 pb-3">Subject-wise Attendance</h3>
          <div className="space-y-4">
            {data.subject_wise.map((s: any) => (
              <div key={s.subject} className="space-y-1.5">
                <div className="flex justify-between text-xs font-semibold">
                  <span className="text-gray-700">{s.subject}</span>
                  <span className={`font-bold ${s.percentage < 75 ? 'text-red-500' : 'text-green-600'}`}>
                    {s.percentage}% ({s.attended}/{s.total})
                  </span>
                </div>
                <div className="w-full h-1.5 bg-gray-100 rounded-full overflow-hidden">
                  <div
                    className={`h-full rounded-full transition-all duration-500 ${s.percentage < 75 ? 'bg-red-400' : 'bg-indigo-500'}`}
                    style={{ width: `${s.percentage}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
