import { useQuery } from '@tanstack/react-query';
import { Bar } from 'react-chartjs-2';
import { Chart as ChartJS, CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend } from 'chart.js';
import { Users, ClipboardList, Brain, BookOpen } from 'lucide-react';
import DashboardLayout from '@/components/layout/DashboardLayout';
import { dashboardService } from '@/services/api';

ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend);

export default function TeacherDashboard() {
  const { data } = useQuery({
    queryKey: ['teacher-dashboard'],
    queryFn: () => dashboardService.teacher().then((r) => r.data),
  });

  const mockStats = {
    total_students: 240,
    today_sessions: 3,
    avg_attendance: 83.2,
    high_risk_students: 12,
    batch_attendance: [
      { batch: 'CSE-A', attendance: 88 },
      { batch: 'CSE-B', attendance: 79 },
      { batch: 'ECE-A', attendance: 84 },
    ],
    upcoming_exams: [
      { name: 'Data Structures Internal', date: '2024-08-15', batch: 'CSE-A' },
      { name: 'OS Mid-Term', date: '2024-08-18', batch: 'CSE-B' },
    ],
  };

  const d = data ?? mockStats;

  const barData = {
    labels: d.batch_attendance?.map((b: any) => b.batch),
    datasets: [{
      label: 'Attendance %',
      data: d.batch_attendance?.map((b: any) => b.attendance),
      backgroundColor: '#3b82f6',
      borderRadius: 6,
    }],
  };

  return (
    <DashboardLayout title="Teacher Dashboard">
      <div className="grid grid-cols-2 gap-5 lg:grid-cols-4">
        {[
          { label: 'My Students', value: d.total_students, icon: <Users size={20} />, bg: 'bg-blue-500' },
          { label: "Today's Classes", value: d.today_sessions, icon: <BookOpen size={20} />, bg: 'bg-green-500' },
          { label: 'Avg Attendance', value: `${d.avg_attendance}%`, icon: <ClipboardList size={20} />, bg: 'bg-amber-500' },
          { label: 'High Risk Students', value: d.high_risk_students, icon: <Brain size={20} />, bg: 'bg-red-500' },
        ].map((stat) => (
          <div key={stat.label} className="rounded-xl bg-white p-5 shadow-card">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs text-gray-500">{stat.label}</p>
                <p className="mt-1 text-2xl font-bold text-gray-800">{stat.value}</p>
              </div>
              <div className={`flex h-11 w-11 items-center justify-center rounded-xl ${stat.bg} text-white`}>
                {stat.icon}
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-2">
        <div className="rounded-xl bg-white p-6 shadow-card">
          <h3 className="mb-4 text-sm font-semibold text-gray-700">Batch-wise Attendance</h3>
          <Bar data={barData} options={{
            responsive: true,
            plugins: { legend: { display: false } },
            scales: { y: { min: 60, max: 100 } },
          }} />
        </div>

        <div className="rounded-xl bg-white p-6 shadow-card">
          <h3 className="mb-4 text-sm font-semibold text-gray-700">Upcoming Exams</h3>
          {d.upcoming_exams?.map((e: any, i: number) => (
            <div key={i} className="mb-3 flex items-start gap-3 rounded-lg bg-orange-50 p-3">
              <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-orange-500 text-white text-xs font-bold">
                {new Date(e.date).getDate()}
              </div>
              <div>
                <p className="text-sm font-medium text-gray-800">{e.name}</p>
                <p className="text-xs text-gray-500">{e.batch} • {e.date}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </DashboardLayout>
  );
}
