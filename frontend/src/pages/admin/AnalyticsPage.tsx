import { useQuery } from '@tanstack/react-query';
import {
  Chart as ChartJS, CategoryScale, LinearScale, BarElement,
  LineElement, PointElement, ArcElement, Title, Tooltip, Legend, Filler,
} from 'chart.js';
import { Bar, Line, Doughnut } from 'react-chartjs-2';
import { BarChart3, Database, Calendar, Clock, RefreshCw } from 'lucide-react';
import DashboardLayout from '@/components/layout/DashboardLayout';
import { dashboardService } from '@/services/api';

ChartJS.register(CategoryScale, LinearScale, BarElement, LineElement, PointElement, ArcElement, Title, Tooltip, Legend, Filler);

export default function AnalyticsPage() {
  const { data: attendanceData } = useQuery({
    queryKey: ['analytics-attendance'],
    queryFn: () => dashboardService.attendanceAnalytics().then((r) => r.data),
  });

  const { data: performanceData } = useQuery({
    queryKey: ['analytics-performance'],
    queryFn: () => dashboardService.performanceAnalytics().then((r) => r.data),
  });

  const mockLogs = [
    { id: '1', user: 'admin@college.edu', action: 'CREATE_STUDENT', resource: 'Student CS21011', time: '10 mins ago', ip: '192.168.1.5' },
    { id: '2', user: 'teacher01@college.edu', action: 'MARK_ATTENDANCE', resource: 'Attendance Session CS201', time: '1 hour ago', ip: '192.168.1.18' },
    { id: '3', user: 'admin@college.edu', action: 'POST_NOTICE', resource: 'Notice End-Sem Exams', time: '2 hours ago', ip: '192.168.1.5' },
    { id: '4', user: 'system_daemon', action: 'DB_BACKUP_SUCCESS', resource: 'Database Dump', time: '6 hours ago', ip: '127.0.0.1' },
  ];

  return (
    <DashboardLayout title="System Analytics & Logs">
      <div className="space-y-6">
        {/* Upper Analytics Charts */}
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          {/* Monthly Attendance Chart */}
          <div className="rounded-xl bg-white p-6 shadow-card border border-gray-100">
            <h2 className="mb-4 text-sm font-semibold text-gray-700 flex items-center gap-2">
              <Calendar size={18} className="text-primary-500" />
              Monthly Attendance Performance
            </h2>
            <Line
              data={{
                labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
                datasets: [{
                  label: 'Average Attendance %',
                  data: [82.5, 84.1, 86.3, 79.8, 83.2, 88.0],
                  borderColor: '#4f46e5',
                  backgroundColor: 'rgba(79,70,229,0.05)',
                  fill: true,
                  tension: 0.4,
                }],
              }}
              options={{
                responsive: true,
                plugins: { legend: { display: false } },
                scales: { y: { min: 70, max: 100 } }
              }}
            />
          </div>

          {/* Fee collection category chart */}
          <div className="rounded-xl bg-white p-6 shadow-card border border-gray-100">
            <h2 className="mb-4 text-sm font-semibold text-gray-700 flex items-center gap-2">
              <BarChart3 size={18} className="text-emerald-500" />
              Fee Allocations by Category
            </h2>
            <Bar
              data={{
                labels: ['Tuition', 'Hostel', 'Transport', 'Library', 'Exams'],
                datasets: [
                  { label: 'Target (INR)', data: [2500000, 1500000, 800000, 300000, 200000], backgroundColor: '#a7f3d0' },
                  { label: 'Collected (INR)', data: [1950000, 1200000, 560000, 210000, 180000], backgroundColor: '#10b981' }
                ],
              }}
              options={{
                responsive: true,
                scales: { y: { beginAtZero: true } }
              }}
            />
          </div>
        </div>

        {/* Lower row: Department distributions and Audit trail */}
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
          {/* Department performance distribution */}
          <div className="rounded-xl bg-white p-6 shadow-card border border-gray-100 lg:col-span-1">
            <h3 className="mb-4 text-sm font-semibold text-gray-700 flex items-center gap-2">
              <RefreshCw size={16} className="text-indigo-500" />
              CGPA Distribution by Dept
            </h3>
            <Doughnut
              data={{
                labels: ['CSE (Avg 8.2)', 'ECE (Avg 7.8)', 'ME (Avg 7.1)', 'CE (Avg 6.9)'],
                datasets: [{
                  data: [8.2, 7.8, 7.1, 6.9],
                  backgroundColor: ['#6366f1', '#f59e0b', '#3b82f6', '#ef4444'],
                  borderWidth: 0,
                }],
              }}
              options={{
                responsive: true,
                cutout: '70%',
              }}
            />
          </div>

          {/* Audit Logs */}
          <div className="rounded-xl bg-white p-6 shadow-card border border-gray-100 lg:col-span-2">
            <h3 className="mb-4 text-sm font-semibold text-gray-700 flex items-center gap-2">
              <Database size={18} className="text-gray-500" />
              System Audit Logs
            </h3>
            <div className="overflow-x-auto">
              <table className="w-full text-xs text-left">
                <thead className="bg-gray-50 text-gray-400 font-bold uppercase">
                  <tr>
                    <th className="px-4 py-2.5">User</th>
                    <th className="px-4 py-2.5">Action</th>
                    <th className="px-4 py-2.5">Target resource</th>
                    <th className="px-4 py-2.5">IP Address</th>
                    <th className="px-4 py-2.5">Timestamp</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100 text-gray-600 font-medium">
                  {mockLogs.map((log) => (
                    <tr key={log.id} className="hover:bg-gray-50/50">
                      <td className="px-4 py-3">{log.user}</td>
                      <td className="px-4 py-3">
                        <span className="rounded bg-blue-50 px-2 py-0.5 font-mono text-[10px] text-blue-700">
                          {log.action}
                        </span>
                      </td>
                      <td className="px-4 py-3 font-semibold text-gray-700">{log.resource}</td>
                      <td className="px-4 py-3 font-mono text-gray-400">{log.ip}</td>
                      <td className="px-4 py-3 text-gray-400 flex items-center gap-1">
                        <Clock size={12} />
                        {log.time}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
